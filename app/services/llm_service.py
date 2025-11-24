# LLM service for generating listings, parsing preferences, and augmenting descriptions

import os
import json
from typing import List, Dict, Any, Optional
# Updated imports for newer versions of langchain
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough

# Custom LLMChain implementation to avoid import issues
class LLMChain:
    """Simple implementation of LLMChain to avoid import issues."""
    
    def __init__(self, llm, prompt):
        self.llm = llm
        self.prompt = prompt
    
    def run(self, **kwargs):
        """Run the chain."""
        # Format the prompt with the provided kwargs
        formatted_prompt = self.prompt.format(**kwargs)
        # Call the language model using the invoke method
        response = self.llm.invoke(formatted_prompt)
        
        # Handle different response types (AIMessage or string)
        if hasattr(response, 'content'):
            return response.content
        return response



from ..models.listing import Listing
from ..models.preference import BuyerPreference

class LLMService:
    """
    Service for interacting with Large Language Models.
    Handles property listing generation, buyer preference parsing, and listing description augmentation.
    """
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.0):
        """
        Initialize the LLM service.
        
        Args:
            model_name: Name of the LLM model to use
            temperature: Temperature parameter for the LLM (higher = more creative)
        """
        # Use ChatOpenAI for chat models like gpt-3.5-turbo
        self.llm = ChatOpenAI(model_name=model_name, temperature=temperature)
        
        # Set up parsers
        self.listing_parser = PydanticOutputParser(pydantic_object=Listing)
        self.preference_parser = PydanticOutputParser(pydantic_object=BuyerPreference)
    
    def generate_listings(self, num_listings: int = 10) -> List[Listing]:
        """
        Generate property listings using the LLM.
        
        Args:
            num_listings: Number of listings to generate
            
        Returns:
            List of generated Listing objects
        """
        listings = []
        
        # Define the prompt template for listing generation
        listing_prompt_template = PromptTemplate(
            input_variables=["neighborhood_name"],
            template="""
            Generate a detailed and realistic real estate listing for a property in the {neighborhood_name} neighborhood.
            
            Make sure to include:
            1. A descriptive neighborhood name
            2. A realistic price (between $300,000 and $2,000,000)
            3. Number of bedrooms (between 1 and 6)
            4. Number of bathrooms (between 1 and 4.5)
            5. House size in square feet (between 500 and 5,000)
            6. A detailed property description (4-6 sentences) highlighting unique features
            7. A neighborhood description (3-5 sentences) about the surrounding area
            
            Format the listing exactly as follows:
            
            Neighborhood: [Neighborhood Name]
            Price: $[Price]
            Bedrooms: [Number]
            Bathrooms: [Number]
            House Size: [Number] sqft
            
            Description: [Property Description]
            
            Neighborhood Description: [Neighborhood Description]
            
            Features: [Feature 1], [Feature 2], [Feature 3], [Feature 4], [Feature 5]
            """
        )
        
        # Generate diverse neighborhoods
        neighborhoods = [
            "Downtown", "Westside Heights", "Oakwood Park", "Riverside", "Green Valley",
            "Sunset Hills", "Lakeview", "Harbor District", "Maple Grove", "Hillcrest",
            "Cedar Ridge", "Brighton Beach", "Pine Woods", "Silver Creek", "Golden Gate"
        ]
        
        # Generate each listing
        for i in range(num_listings):
            # Pick a neighborhood (cycling through the list)
            neighborhood = neighborhoods[i % len(neighborhoods)]
            
            # Create a chain for this listing
            listing_chain = LLMChain(
                llm=self.llm,
                prompt=listing_prompt_template
            )
            
            # Generate the listing text
            listing_text = listing_chain.run(neighborhood_name=neighborhood)
            
            # Parse the listing text into structured data
            try:
                listing_data = self._parse_listing_text(listing_text)
                # Create a Listing object
                listing = Listing(**listing_data)
                listings.append(listing)
            except Exception as e:
                print(f"Error parsing listing {i+1}: {str(e)}")
                # If there's an error, skip this listing
                continue
                
        return listings
    
    def _parse_listing_text(self, listing_text: str) -> Dict[str, Any]:
        """
        Parse raw listing text into a structured dictionary.
        
        Args:
            listing_text: Raw text of the generated listing
            
        Returns:
            Dictionary with parsed listing data
        """
        # Split the text into lines
        lines = [line.strip() for line in listing_text.strip().split("\n") if line.strip()]
        
        # Initialize data dictionary
        data = {}
        
        # Parse each section
        current_section = None
        section_text = ""
        
        for line in lines:
            if ":" in line and line.split(":")[0] in ["Neighborhood", "Price", "Bedrooms", "Bathrooms", "House Size", "Description", "Neighborhood Description", "Features"]:
                # Save previous section if it exists
                if current_section and section_text:
                    data[current_section.lower().replace(" ", "_")] = section_text.strip()
                
                # Start new section
                parts = line.split(":", 1)
                current_section = parts[0].strip()
                section_text = parts[1].strip() if len(parts) > 1 else ""
            else:
                # Continue with current section
                section_text += " " + line
        
        # Add the last section
        if current_section and section_text:
            data[current_section.lower().replace(" ", "_")] = section_text.strip()
        
        # Process specific fields
        if "bedrooms" in data:
            try:
                data["bedrooms"] = int(data["bedrooms"])
            except ValueError:
                # Default to 3 bedrooms if parsing fails
                data["bedrooms"] = 3
                
        if "bathrooms" in data:
            try:
                data["bathrooms"] = float(data["bathrooms"])
            except ValueError:
                # Default to 2 bathrooms if parsing fails
                data["bathrooms"] = 2.0
        
        if "features" in data:
            # Convert comma-separated features to list
            data["features"] = [feature.strip() for feature in data["features"].split(",")]
        
        return data
    
    def parse_buyer_preferences(self, preference_texts: List[str]) -> BuyerPreference:
        """
        Parse natural language buyer preferences into structured data.
        
        Args:
            preference_texts: List of natural language preference statements
            
        Returns:
            BuyerPreference object with structured preferences
        """
        # Combine all preference texts
        combined_text = " ".join(preference_texts)
        
        # Create a prompt for parsing preferences
        preference_prompt_template = PromptTemplate(
            input_variables=["preference_text"],
            template="""
            Based on the following buyer preferences, extract structured information about what they're looking for in a property.
            
            Buyer preferences: {preference_text}
            
            Extract the following information (if mentioned):
            1. Minimum and maximum number of bedrooms
            2. Minimum and maximum number of bathrooms
            3. Price range (minimum and maximum) - IMPORTANT: If they mention a price limit like "Price less than $900000", set max_price to 900000
            4. House size range (minimum and maximum square feet)
            5. Preferred neighborhoods or areas
            6. Important features or amenities
            7. Transportation preferences
            8. Neighborhood characteristics
            
            PAY SPECIAL ATTENTION to numeric constraints like price limits and ranges. These MUST be accurately extracted.
            
            Format your response as a JSON object with these fields:
            {{
                "min_bedrooms": [number or null],
                "max_bedrooms": [number or null],
                "min_bathrooms": [number or null],
                "max_bathrooms": [number or null],
                "min_price": [number or null],
                "max_price": [number or null],
                "min_size": [number or null],
                "max_size": [number or null],
                "preferred_neighborhoods": [list of strings or null],
                "preferred_features": [list of strings or null],
                "housing_size_description": [string or null],
                "important_features": [string or null],
                "desired_amenities": [string or null],
                "transportation_preferences": [string or null],
                "neighborhood_preferences": [string or null]
            }}
            
            CRITICALLY IMPORTANT: Make sure to set max_price to a numeric value (without commas or $ signs) if there is ANY mention of a maximum price or price limit in the preferences.
            """
        )
        
        # Create the chain
        preference_chain = LLMChain(
            llm=self.llm,
            prompt=preference_prompt_template
        )
        
        # Run the chain
        json_str = preference_chain.run(preference_text=combined_text)
        
        try:
            # Parse the JSON response
            preference_data = json.loads(json_str)
            
            # Add raw preferences
            preference_data["raw_preferences"] = preference_texts
            
            # Special handling for price - extract max_price from text if not found
            if preference_data.get("max_price") is None:
                # Look for price constraints in the raw preferences
                for text in preference_texts:
                    if "price less than" in text.lower() or "maximum price" in text.lower():
                        # Extract numeric value - crude but effective approach
                        import re
                        price_match = re.search(r'\$?(\d{1,3}(?:,\d{3})*(?:\.\d+)?)', text)
                        if price_match:
                            price_str = price_match.group(1).replace(',', '')
                            try:
                                preference_data["max_price"] = float(price_str)
                                print(f"Extracted max_price: ${preference_data['max_price']:,.2f}")
                            except ValueError:
                                pass
            
            # Create and return BuyerPreference object
            buyer_pref = BuyerPreference(**preference_data)
            
            # Debug output
            if buyer_pref.max_price is not None:
                print(f"Using max price constraint: ${buyer_pref.max_price:,.2f}")
            
            return buyer_pref
        except json.JSONDecodeError:
            # If JSON parsing fails, create a minimal preference object with just the raw text
            return BuyerPreference(raw_preferences=preference_texts)
    
    def augment_listing_description(self, listing: Listing, preferences: BuyerPreference) -> str:
        """
        Augment a listing description based on buyer preferences.
        
        Args:
            listing: The property listing to augment
            preferences: The buyer's preferences
            
        Returns:
            Augmented description text
        """
        # Create a prompt for augmenting the description
        augment_prompt_template = PromptTemplate(
            input_variables=["listing_details", "preferences", "original_description"],
            template="""
            You are a real estate agent trying to personalize a property description for a potential buyer.
            
            Property details:
            {listing_details}
            
            Buyer's preferences:
            {preferences}
            
            Original property description:
            {original_description}
            
            Rewrite the property description to highlight aspects that would appeal to this buyer based on their preferences.
            Make sure to:
            1. Emphasize features that match their preferences
            2. Do NOT change any factual information about the property
            3. Maintain a professional but persuasive tone
            4. Keep approximately the same length as the original
            
            Personalized description:
            """
        )
        
        # Create listing details text
        listing_details = f"""
        Neighborhood: {listing.neighborhood}
        Price: {listing.price}
        Bedrooms: {listing.bedrooms}
        Bathrooms: {listing.bathrooms}
        House Size: {listing.house_size}
        Features: {', '.join(listing.features) if listing.features else 'None specified'}
        """
        
        # Create preferences text
        preferences_text = preferences.get_embedding_text()
        
        # Create the chain
        augment_chain = LLMChain(
            llm=self.llm,
            prompt=augment_prompt_template
        )
        
        # Run the chain
        augmented_description = augment_chain.run(
            listing_details=listing_details,
            preferences=preferences_text,
            original_description=listing.description
        )
        
        return augmented_description.strip()
