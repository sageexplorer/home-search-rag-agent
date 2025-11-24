"""
Tests for the Listing model and related functionality.
"""

import unittest
import sys
import os

# Add the parent directory to the path to import the app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.models.listing import Listing

class TestListing(unittest.TestCase):
    """Test cases for the Listing model."""

    def setUp(self):
        """Set up test fixtures."""
        # Create a sample listing
        self.listing = Listing(
            neighborhood="Test Neighborhood",
            price="$500,000",
            bedrooms=3,
            bathrooms=2,
            house_size="1,800 sqft",
            description="This is a test description for a lovely home.",
            neighborhood_description="This is a great neighborhood with many amenities.",
            features=["Backyard", "Garage", "Updated Kitchen"]
        )

    def test_listing_creation(self):
        """Test that a listing can be created with the correct attributes."""
        self.assertEqual(self.listing.neighborhood, "Test Neighborhood")
        self.assertEqual(self.listing.price, "$500,000")
        self.assertEqual(self.listing.bedrooms, 3)
        self.assertEqual(self.listing.bathrooms, 2)
        self.assertEqual(self.listing.house_size, "1,800 sqft")
        self.assertEqual(self.listing.description, "This is a test description for a lovely home.")
        self.assertEqual(self.listing.neighborhood_description, "This is a great neighborhood with many amenities.")
        self.assertListEqual(self.listing.features, ["Backyard", "Garage", "Updated Kitchen"])

    def test_to_dict(self):
        """Test the to_dict method converts a listing to a dictionary correctly."""
        listing_dict = self.listing.to_dict()
        
        self.assertIsInstance(listing_dict, dict)
        self.assertEqual(listing_dict["neighborhood"], "Test Neighborhood")
        self.assertEqual(listing_dict["price"], "$500,000")
        self.assertEqual(listing_dict["bedrooms"], 3)
        self.assertEqual(listing_dict["bathrooms"], 2)
        self.assertEqual(listing_dict["house_size"], "1,800 sqft")
        self.assertEqual(listing_dict["description"], "This is a test description for a lovely home.")
        self.assertEqual(listing_dict["features"], ["Backyard", "Garage", "Updated Kitchen"])

    def test_from_dict(self):
        """Test the from_dict class method creates a listing from a dictionary correctly."""
        listing_dict = {
            "neighborhood": "Another Neighborhood",
            "price": "$600,000",
            "bedrooms": 4,
            "bathrooms": 3,
            "house_size": "2,200 sqft",
            "description": "Another test description.",
            "neighborhood_description": "Another neighborhood description.",
            "features": ["Pool", "Fireplace"]
        }
        
        listing = Listing.from_dict(listing_dict)
        
        self.assertIsInstance(listing, Listing)
        self.assertEqual(listing.neighborhood, "Another Neighborhood")
        self.assertEqual(listing.price, "$600,000")
        self.assertEqual(listing.bedrooms, 4)
        self.assertEqual(listing.bathrooms, 3)
        self.assertEqual(listing.house_size, "2,200 sqft")
        self.assertEqual(listing.description, "Another test description.")
        self.assertEqual(listing.neighborhood_description, "Another neighborhood description.")
        self.assertListEqual(listing.features, ["Pool", "Fireplace"])

    def test_get_embedding_text(self):
        """Test that get_embedding_text returns a non-empty string containing listing details."""
        embedding_text = self.listing.get_embedding_text()
        
        self.assertIsInstance(embedding_text, str)
        self.assertGreater(len(embedding_text), 0)
        
        # Check that the embedding text contains key information
        self.assertIn("Test Neighborhood", embedding_text)
        self.assertIn("$500,000", embedding_text)
        self.assertIn("3", embedding_text)  # Bedrooms
        self.assertIn("2", embedding_text)  # Bathrooms
        self.assertIn("1,800 sqft", embedding_text)
        self.assertIn("Backyard", embedding_text)
        self.assertIn("Garage", embedding_text)
        self.assertIn("Updated Kitchen", embedding_text)

if __name__ == '__main__':
    unittest.main()
