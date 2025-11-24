# Matching service for finding and personalizing property listings

from typing import List, Dict, Any, Optional, Tuple
import json

from ..models.listing import Listing
from ..models.preference import BuyerPreference
from .llm_service import LLMService
from .vector_db_service import VectorDBService

class MatchingService:
    """
    Service for matching buyer preferences with property listings.
    Coordinates between the LLM service and vector DB service to find and personalize listings.
    """
    
    def __init__(self, llm_service: Optional[LLMService] = None, vector_db_service: Optional[VectorDBService] = None):
        """
        Initialize the matching service.
        
        Args:
            llm_service: Service for LLM operations (created if not provided)
            vector_db_service: Service for vector DB operations (created if not provided)
        """
        self.llm_service = llm_service or LLMService()
        self.vector_db_service = vector_db_service or VectorDBService()
    
    def generate_and_store_listings(self, num_listings: int = 10, save_to_file: bool = True) -> List[Listing]:
        """
        Generate property listings and store them in the vector database.
        
        Args:
            num_listings: Number of listings to generate
            save_to_file: Whether to save the listings to a file
            
        Returns:
            List of generated listings
        """
        print(f"Generating {num_listings} property listings...")
        listings = self.llm_service.generate_listings(num_listings)
        
        print(f"Storing {len(listings)} listings in the vector database...")
        self.vector_db_service.add_listings(listings)
        
        # Optionally save listings to a file
        if save_to_file:
            self._save_listings_to_file(listings)
        
        print(f"Successfully generated and stored {len(listings)} listings.")
        return listings
    
    def _save_listings_to_file(self, listings: List[Listing], file_path: str = "HomeMatch/data/listings.json") -> None:
        """
        Save listings to a JSON file.
        
        Args:
            listings: List of listings to save
            file_path: Path to save the listings to
        """
        try:
            # Create directory if it doesn't exist
            import os
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Convert listings to dictionaries
            listing_dicts = [listing.to_dict() for listing in listings]
            
            # Write to file
            with open(file_path, 'w') as f:
                json.dump(listing_dicts, f, indent=2)
                
            print(f"Saved {len(listings)} listings to {file_path}")
        except Exception as e:
            print(f"Error saving listings to file: {str(e)}")
    
    def load_listings_from_file(self, file_path: str = "HomeMatch/data/listings.json") -> List[Listing]:
        """
        Load listings from a JSON file.
        
        Args:
            file_path: Path to load the listings from
            
        Returns:
            List of loaded listings
        """
        try:
            # Read from file
            with open(file_path, 'r') as f:
                listing_dicts = json.load(f)
            
            # Convert dictionaries to listings
            listings = [Listing(**listing_dict) for listing_dict in listing_dicts]
            
            print(f"Loaded {len(listings)} listings from {file_path}")
            return listings
        except Exception as e:
            print(f"Error loading listings from file: {str(e)}")
            return []
    
    def parse_buyer_preferences(self, preference_texts: List[str]) -> BuyerPreference:
        """
        Parse buyer preferences from natural language statements.
        
        Args:
            preference_texts: List of natural language preference statements
            
        Returns:
            Structured buyer preferences
        """
        return self.llm_service.parse_buyer_preferences(preference_texts)
    
    def find_matching_listings(self, 
                             preferences: BuyerPreference, 
                             n_results: int = 5,
                             apply_filters: bool = True) -> List[Dict[str, Any]]:
        """
        Find listings that match the given buyer preferences.
        
        Args:
            preferences: Buyer preferences to match
            n_results: Number of results to return
            apply_filters: Whether to apply structured filters
            
        Returns:
            List of matching listings with similarity scores
        """
        if apply_filters:
            return self.vector_db_service.filter_and_search_listings(preferences, n_results)
        else:
            return self.vector_db_service.search_listings(preferences, n_results)
    
    def personalize_listing_descriptions(self, 
                                       matches: List[Dict[str, Any]], 
                                       preferences: BuyerPreference) -> List[Dict[str, Any]]:
        """
        Personalize listing descriptions based on buyer preferences.
        
        Args:
            matches: List of matching listings with similarity scores
            preferences: Buyer preferences to personalize for
            
        Returns:
            Matches with personalized descriptions
        """
        for match in matches:
            listing = match['listing']
            
            # Augment the description
            personalized_description = self.llm_service.augment_listing_description(listing, preferences)
            
            # Add the personalized description to the match
            match['personalized_description'] = personalized_description
        
        return matches
    
    def match_and_personalize(self, 
                             preference_texts: List[str], 
                             n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Complete workflow to match and personalize listings.
        
        Args:
            preference_texts: List of natural language preference statements
            n_results: Number of results to return
            
        Returns:
            List of personalized listings
        """
        # 1. Parse buyer preferences
        print("Parsing buyer preferences...")
        preferences = self.parse_buyer_preferences(preference_texts)
        
        # 2. Find matching listings
        print(f"Finding up to {n_results} matching listings...")
        matches = self.find_matching_listings(preferences, n_results)
        
        # 3. Personalize descriptions
        print("Personalizing listing descriptions...")
        personalized_matches = self.personalize_listing_descriptions(matches, preferences)
        
        return personalized_matches
    
    def format_results_for_display(self, matches: List[Dict[str, Any]]) -> str:
        """
        Format the matching results for display.
        
        Args:
            matches: List of matches with personalized descriptions
            
        Returns:
            Formatted string for display
        """
        if not matches:
            return "No matching listings found."
        
        result = "--- HomeMatch Results ---\n\n"
        
        for i, match in enumerate(matches):
            listing = match['listing']
            similarity = match['similarity']
            personalized_description = match.get('personalized_description', listing.description)
            
            result += f"Match #{i+1} (Similarity: {similarity:.2f})\n"
            result += f"Neighborhood: {listing.neighborhood}\n"
            result += f"Price: {listing.price}\n"
            result += f"Bedrooms: {listing.bedrooms}\n"
            result += f"Bathrooms: {listing.bathrooms}\n"
            result += f"House Size: {listing.house_size}\n"
            result += f"\nPersonalized Description:\n{personalized_description}\n"
            result += f"\nNeighborhood Description:\n{listing.neighborhood_description}\n"
            
            if listing.features:
                result += f"\nFeatures: {', '.join(listing.features)}\n"
                
            result += "\n" + "-"*50 + "\n\n"
        
        return result
