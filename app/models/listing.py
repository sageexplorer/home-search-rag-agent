# Property listing model definitions

from pydantic import BaseModel, Field
from typing import List, Optional

class Listing(BaseModel):
    """
    Model for real estate property listings.
    Contains all the details of a property listing including facts and descriptions.
    """
    neighborhood: str = Field(..., description="The neighborhood or area where the property is located")
    price: str = Field(..., description="The listing price of the property")
    bedrooms: int = Field(..., description="Number of bedrooms in the property")
    bathrooms: float = Field(..., description="Number of bathrooms in the property")
    house_size: str = Field(..., description="Size of the property in square feet or meters")
    description: str = Field(..., description="Detailed description of the property")
    neighborhood_description: str = Field(..., description="Description of the neighborhood and surrounding area")
    
    # Optional fields for additional features
    features: Optional[List[str]] = Field(default=None, description="List of property features")
    year_built: Optional[int] = Field(default=None, description="Year the property was built")
    lot_size: Optional[str] = Field(default=None, description="Size of the lot")
    property_type: Optional[str] = Field(default="House", description="Type of property (House, Condo, Apartment, etc.)")
    
    def to_dict(self) -> dict:
        """Convert the listing to a dictionary format suitable for database storage."""
        return self.dict()
    
    @classmethod
    def from_dict(cls, data: dict) -> "Listing":
        """Create a Listing instance from a dictionary."""
        return cls(**data)
    
    def get_embedding_text(self) -> str:
        """
        Get the text to be used for generating embeddings.
        This combines the most relevant fields for semantic search.
        """
        return f"""
        Neighborhood: {self.neighborhood}
        Price: {self.price}
        Bedrooms: {self.bedrooms}
        Bathrooms: {self.bathrooms}
        House Size: {self.house_size}
        Description: {self.description}
        Neighborhood Description: {self.neighborhood_description}
        Features: {', '.join(self.features) if self.features else ''}
        Property Type: {self.property_type or ''}
        """
