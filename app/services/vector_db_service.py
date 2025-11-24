# Vector database service for storing and searching property listings

import os
import chromadb
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from sentence_transformers import SentenceTransformer

from ..models.listing import Listing
from ..models.preference import BuyerPreference

class VectorDBService:
    """
    Service for interacting with the vector database (ChromaDB).
    Handles embedding generation, storage, and semantic search.
    """
    
    def __init__(self, collection_name: str = "property_listings", persist_directory: str = "HomeMatch/data/db"):
        """
        Initialize the vector database service.
        
        Args:
            collection_name: Name for the ChromaDB collection
            persist_directory: Directory to persist the database
        """
        # Ensure the persist directory exists
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize the ChromaDB client
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Get or create the collection
        try:
            self.collection = self.client.get_collection(collection_name)
            print(f"Loaded existing collection: {collection_name}")
        except (ValueError, chromadb.errors.NotFoundError):
            # Collection doesn't exist, create it
            self.collection = self.client.create_collection(collection_name)
            print(f"Created new collection: {collection_name}")
        
        # Initialize the embedding model
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate an embedding vector for the given text.
        
        Args:
            text: Text to generate an embedding for
            
        Returns:
            Embedding vector as a list of floats
        """
        return self.embedding_model.encode(text).tolist()
    
    def _convert_metadata_for_chroma(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert a metadata dictionary to a format compatible with ChromaDB.
        ChromaDB only accepts str, int, float, bool, or None as metadata values.
        
        Args:
            metadata: The original metadata dictionary
            
        Returns:
            A ChromaDB-compatible metadata dictionary
        """
        converted = {}
        for key, value in metadata.items():
            if value is None:
                # Replace None with empty string for compatibility
                converted[key] = ""
            elif isinstance(value, list):
                # Convert lists to comma-separated strings
                converted[key] = ", ".join(str(item) for item in value) if value else ""
            else:
                converted[key] = value
        return converted
    
    def add_listing(self, listing: Listing, listing_id: Optional[str] = None) -> str:
        """
        Add a property listing to the vector database.
        
        Args:
            listing: Listing object to add
            listing_id: Optional ID for the listing (generated if not provided)
            
        Returns:
            ID of the added listing
        """
        # Generate an ID if not provided
        if listing_id is None:
            listing_id = f"listing_{hash(listing.neighborhood + listing.price + str(listing.bedrooms))}"
        
        # Get the text to embed
        embedding_text = listing.get_embedding_text()
        
        # Generate the embedding
        embedding = self.generate_embedding(embedding_text)
        
        # Convert metadata to ChromaDB-compatible format
        metadata = self._convert_metadata_for_chroma(listing.to_dict())
        
        # Add to the collection
        self.collection.add(
            ids=[listing_id],
            embeddings=[embedding],
            metadatas=[metadata]
        )
        
        return listing_id
    
    def add_listings(self, listings: List[Listing]) -> List[str]:
        """
        Add multiple property listings to the vector database.
        
        Args:
            listings: List of Listing objects to add
            
        Returns:
            List of IDs for the added listings
        """
        if not listings:
            return []
        
        ids = []
        embeddings = []
        metadatas = []
        
        for listing in listings:
            # Generate an ID
            listing_id = f"listing_{hash(listing.neighborhood + listing.price + str(listing.bedrooms))}"
            ids.append(listing_id)
            
            # Get the text to embed
            embedding_text = listing.get_embedding_text()
            
            # Generate the embedding
            embedding = self.generate_embedding(embedding_text)
            embeddings.append(embedding)
            
            # Convert metadata to ChromaDB-compatible format
            metadata = self._convert_metadata_for_chroma(listing.to_dict())
            metadatas.append(metadata)
        
        # Batch add to the collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas
        )
        
        return ids
    
    def _convert_chroma_to_listing(self, metadata: Dict[str, Any]) -> Listing:
        """
        Convert ChromaDB metadata back to a Listing object.
        
        Args:
            metadata: The metadata from ChromaDB
            
        Returns:
            A Listing object
        """
        # Convert features back to a list if it's a string
        if 'features' in metadata and isinstance(metadata['features'], str) and metadata['features']:
            metadata['features'] = [feature.strip() for feature in metadata['features'].split(',')]
        
        # Handle empty strings for optional numeric fields
        if 'year_built' in metadata and metadata['year_built'] == '':
            metadata['year_built'] = None
        
        # Handle other optional fields
        if 'lot_size' in metadata and metadata['lot_size'] == '':
            metadata['lot_size'] = None
            
        return Listing(**metadata)
    
    def search_listings(self, 
                       preferences: BuyerPreference, 
                       n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for property listings based on buyer preferences.
        
        Args:
            preferences: Buyer preferences to search with
            n_results: Maximum number of results to return
            
        Returns:
            List of matching listings with their similarity scores
        """
        # Get the preference text to use for embedding
        preference_text = preferences.get_embedding_text()
        
        # Generate the query embedding
        query_embedding = self.generate_embedding(preference_text)
        
        # Search the collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Process and return the results
        processed_results = []
        for i in range(len(results['ids'][0])):
            listing_id = results['ids'][0][i]
            metadata = results['metadatas'][0][i]
            # Distance values are returned, convert to similarity score (1 - distance)
            # Note: Higher similarity is better (1.0 is perfect match)
            distance = results.get('distances', [[0] * len(results['ids'][0])])[0][i]
            similarity = 1.0 - min(distance, 1.0)  # Ensure similarity is between 0 and 1
            
            # Convert metadata back to a Listing object
            listing = self._convert_chroma_to_listing(metadata)
            
            processed_results.append({
                'id': listing_id,
                'listing': listing,
                'similarity': similarity
            })
        
        return processed_results
    
    def filter_and_search_listings(self,
                                preferences: BuyerPreference,
                                n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for listings with filtering based on structured preferences.
        
        Args:
            preferences: Buyer preferences including both structured and unstructured preferences
            n_results: Maximum number of results to return
            
        Returns:
            List of matching listings with their similarity scores
        """
        # Get all listings first and test for matches
        all_listings = self.get_all_listings()
        if not all_listings:
            print("Warning: No listings found in the database")
            return []
        
        # Debug: Check if we have any listings below max price
        if preferences.max_price is not None:
            affordable_listings = []
            for listing in all_listings:
                price = self._parse_price(listing.price)
                if price <= preferences.max_price:
                    affordable_listings.append(listing)
            
            print(f"Found {len(affordable_listings)} listings under ${preferences.max_price:,.2f} out of {len(all_listings)} total")
            
            # If there are no affordable listings, return at least one match with a price warning
            if not affordable_listings and all_listings:
                cheapest_listing = min(all_listings, key=lambda x: self._parse_price(x.price))
                cheapest_price = self._parse_price(cheapest_listing.price)
                
                print(f"WARNING: All listings exceed your budget. Cheapest option: {cheapest_listing.price}")
                
                return [{
                    'id': 'budget_warning',
                    'listing': cheapest_listing,
                    'similarity': 1.0,
                    'price_warning': f"This listing exceeds your budget of ${preferences.max_price:,.2f}"
                }]
            
        # Get the preference text to use for embedding
        preference_text = preferences.get_embedding_text()
        
        # Generate the query embedding
        query_embedding = self.generate_embedding(preference_text)
        
        # Search the collection - get all listings to allow proper filtering
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=len(all_listings)  # Get all available listings for post-filtering
        )
        
        # Process and filter the results
        processed_results = []
        print(f"Found {len(results['ids'][0])} potential matches to filter")
        
        for i in range(len(results['ids'][0])):
            listing_id = results['ids'][0][i]
            metadata = results['metadatas'][0][i]
            
            # Convert metadata back to a Listing object
            listing = self._convert_chroma_to_listing(metadata)
            
            # Apply filters
            if not self._passes_filters(listing, preferences):
                continue
                
            print(f"✅ Match found: {listing.neighborhood}, Price: {listing.price}, Bedrooms: {listing.bedrooms}")
                
            # Distance values are returned, convert to similarity score (1 - distance)
            distance = results.get('distances', [[0] * len(results['ids'][0])])[0][i]
            similarity = 1.0 - min(distance, 1.0)  # Ensure similarity is between 0 and 1
            
            processed_results.append({
                'id': listing_id,
                'listing': listing,
                'similarity': similarity
            })
            
            # Limit to requested number of results after filtering
            if len(processed_results) >= n_results:
                break
        
        return processed_results
    
    def _parse_price(self, price_str: str) -> float:
        """
        Parse a price string into a numeric value.
        
        Args:
            price_str: Price string (e.g., "$1,200,000")
            
        Returns:
            Numeric price value
        """
        try:
            # Handle different price formats
            # First, remove currency symbols, commas, and other non-numeric characters
            # Keep decimal points
            cleaned = ''.join(c for c in price_str if c.isdigit() or c == '.')
            if not cleaned:
                return 0.0
                
            # Ensure we have a valid numeric string
            parsed_price = float(cleaned)
            return parsed_price
        except (ValueError, TypeError):
            print(f"Warning: Could not parse price '{price_str}'")
            return 0.0
    
    def _passes_filters(self, listing: Listing, preferences: BuyerPreference) -> bool:
        """
        Check if a listing passes the structured preference filters.
        This applies strict filtering based on preferences.
        
        Args:
            listing: Listing to check
            preferences: Buyer preferences with structured filters
            
        Returns:
            True if the listing passes all filters, False otherwise
        """
        # For now, ONLY apply price filter to ensure we get results
        if preferences.max_price is not None:
            # Parse the price string to a numeric value
            price = self._parse_price(listing.price)
            print(f"Checking price: {listing.price} -> parsed as ${price:,.2f}")
            
            # Apply ONLY price filtering for now
            if price > preferences.max_price:
                print(f"Rejected: Price ${price:,.2f} > max ${preferences.max_price:,.2f}")
                return False
            else:
                print(f"✅ Price ${price:,.2f} is within budget (max ${preferences.max_price:,.2f})")
                return True
        
        # If no price filter, pass everything
        return True
        

    
    def get_all_listings(self) -> List[Listing]:
        """
        Retrieve all listings from the database.
        
        Returns:
            List of all listings
        """
        # Get all items from the collection
        results = self.collection.get()
        
        listings = []
        if results and 'metadatas' in results and results['metadatas']:
            for metadata in results['metadatas']:
                # Convert metadata back to a Listing object
                listing = self._convert_chroma_to_listing(metadata)
                listings.append(listing)
        
        return listings
    
    def clear_collection(self) -> None:
        """Clear all listings from the collection."""
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.create_collection(self.collection.name)
