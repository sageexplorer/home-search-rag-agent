# Buyer preference model definitions

from pydantic import BaseModel, Field
from typing import List, Optional

class BuyerPreference(BaseModel):
    """
    Model for buyer preferences used for matching with property listings.
    Includes both structured preferences and natural language descriptions.
    """
    # Structured preferences (optional since they might come from natural language)
    min_bedrooms: Optional[int] = Field(default=None, description="Minimum number of bedrooms desired")
    max_bedrooms: Optional[int] = Field(default=None, description="Maximum number of bedrooms desired")
    min_bathrooms: Optional[float] = Field(default=None, description="Minimum number of bathrooms desired")
    max_bathrooms: Optional[float] = Field(default=None, description="Maximum number of bathrooms desired")
    min_price: Optional[float] = Field(default=None, description="Minimum price budget")
    max_price: Optional[float] = Field(default=None, description="Maximum price budget")
    min_size: Optional[int] = Field(default=None, description="Minimum house size in square feet")
    max_size: Optional[int] = Field(default=None, description="Maximum house size in square feet")
    preferred_neighborhoods: Optional[List[str]] = Field(default=None, description="List of preferred neighborhoods")
    preferred_features: Optional[List[str]] = Field(default=None, description="List of preferred features")
    
    # Natural language preferences
    housing_size_description: Optional[str] = Field(default=None, description="Natural language description of desired house size")
    important_features: Optional[str] = Field(default=None, description="Description of important features for the property")
    desired_amenities: Optional[str] = Field(default=None, description="Description of desired amenities")
    transportation_preferences: Optional[str] = Field(default=None, description="Description of transportation preferences")
    neighborhood_preferences: Optional[str] = Field(default=None, description="Description of neighborhood preferences")
    
    # Raw preference text (for semantic matching)
    raw_preferences: Optional[List[str]] = Field(default=None, description="Raw preference text as provided by the user")
    
    def to_dict(self) -> dict:
        """Convert the preference to a dictionary format."""
        return self.dict()
    
    @classmethod
    def from_dict(cls, data: dict) -> "BuyerPreference":
        """Create a BuyerPreference instance from a dictionary."""
        return cls(**data)
    
    def get_embedding_text(self) -> str:
        """
        Get the text to be used for generating embeddings.
        This combines the most relevant fields for semantic search.
        """
        # Start with raw preferences if available
        if self.raw_preferences:
            text = " ".join(self.raw_preferences)
        else:
            text = ""
            
        # Add structured preferences if available
        structured_prefs = []
        if self.min_bedrooms:
            structured_prefs.append(f"At least {self.min_bedrooms} bedrooms")
        if self.max_bedrooms:
            structured_prefs.append(f"No more than {self.max_bedrooms} bedrooms")
        if self.min_bathrooms:
            structured_prefs.append(f"At least {self.min_bathrooms} bathrooms")
        if self.max_bathrooms:
            structured_prefs.append(f"No more than {self.max_bathrooms} bathrooms")
        if self.min_price:
            structured_prefs.append(f"Minimum price of ${self.min_price:,.2f}")
        if self.max_price:
            structured_prefs.append(f"Maximum price of ${self.max_price:,.2f}")
        if self.min_size:
            structured_prefs.append(f"At least {self.min_size} square feet")
        if self.max_size:
            structured_prefs.append(f"No more than {self.max_size} square feet")
        if self.preferred_neighborhoods:
            structured_prefs.append(f"Preferred neighborhoods: {', '.join(self.preferred_neighborhoods)}")
        if self.preferred_features:
            structured_prefs.append(f"Preferred features: {', '.join(self.preferred_features)}")
            
        if structured_prefs:
            text += " " + " ".join(structured_prefs)
            
        # Add natural language descriptions if available
        if self.housing_size_description:
            text += f" House size: {self.housing_size_description}"
        if self.important_features:
            text += f" Important features: {self.important_features}"
        if self.desired_amenities:
            text += f" Desired amenities: {self.desired_amenities}"
        if self.transportation_preferences:
            text += f" Transportation: {self.transportation_preferences}"
        if self.neighborhood_preferences:
            text += f" Neighborhood: {self.neighborhood_preferences}"
            
        return text.strip()

class BuyerPreferenceQuestion(BaseModel):
    """
    Model for questions used to gather buyer preferences.
    """
    question_text: str = Field(..., description="The text of the question")
    question_type: str = Field(default="open", description="Type of question (open, multiple_choice, etc.)")
    options: Optional[List[str]] = Field(default=None, description="Options for multiple choice questions")
    
    def to_dict(self) -> dict:
        """Convert the question to a dictionary format."""
        return self.dict()
    
    @classmethod
    def from_dict(cls, data: dict) -> "BuyerPreferenceQuestion":
        """Create a BuyerPreferenceQuestion instance from a dictionary."""
        return cls(**data)
