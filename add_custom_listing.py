# Script to add a custom listing to the ChromaDB database

import os
import sys
from dotenv import load_dotenv

# Add the parent directory to the path so we can import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from HomeMatch.app.models.listing import Listing
from HomeMatch.app.services.vector_db_service import VectorDBService

# Load environment variables
load_dotenv()

def add_affordable_listing():
    """Add a custom listing under $900k to the database."""
    print("Adding a new affordable listing to the database...")
    
    # Create a new listing object with a price under $900k
    affordable_listing = Listing(
        neighborhood="Affordable Heights",
        price="$850,000",
        bedrooms=3,
        bathrooms=2.5,
        house_size="2,200 sqft",
        description="This charming property features an open floor plan, renovated kitchen with stainless steel appliances, and hardwood floors throughout. The spacious living room opens to a beautifully landscaped backyard perfect for entertaining. The primary bedroom includes a walk-in closet and en-suite bathroom.",
        neighborhood_description="Affordable Heights is a family-friendly neighborhood with excellent schools and parks. It offers a perfect balance of suburban tranquility and urban convenience with shopping centers and restaurants just minutes away.",
        features=["Open floor plan", "Renovated kitchen", "Hardwood floors", "Landscaped backyard", "Walk-in closet"],
        property_type="House"
    )
    
    # Initialize the vector database service
    db_service = VectorDBService()
    
    # Add the listing to the database
    listing_id = db_service.add_listing(affordable_listing)
    
    print(f"Added new listing with ID: {listing_id}")
    print(f"Neighborhood: {affordable_listing.neighborhood}")
    print(f"Price: {affordable_listing.price}")
    print(f"Bedrooms: {affordable_listing.bedrooms}")
    print(f"Bathrooms: {affordable_listing.bathrooms}")
    print(f"House Size: {affordable_listing.house_size}")
    
    # Verify listings in database
    all_listings = db_service.get_all_listings()
    print(f"\nTotal listings in database: {len(all_listings)}")
    
    # Print price range
    prices = [db_service._parse_price(listing.price) for listing in all_listings]
    if prices:
        print(f"Price range: ${min(prices):,.2f} - ${max(prices):,.2f}")
        affordable_count = sum(1 for p in prices if p <= 900000)
        print(f"Listings under $900k: {affordable_count} out of {len(prices)}")
    
    return affordable_listing

if __name__ == "__main__":
    add_affordable_listing()
    print("\nRun 'python home_match_app.py --sample' to test with the new listing")
