# Main application entry point for HomeMatch

import os
import argparse
import json
import sys
from typing import List, Dict, Any

from .models.listing import Listing
from .models.preference import BuyerPreference, BuyerPreferenceQuestion
from .services.llm_service import LLMService
from .services.vector_db_service import VectorDBService
from .services.matching_service import MatchingService
import dotenv
# load environment variables from .env file
dotenv.load_dotenv()


def setup_api_key() -> None:
    """Set up the OpenAI API key from environment variable or user input."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("OpenAI API key not found in environment variables.")
        api_key = input("Please enter your OpenAI API key: ")
        os.environ["OPENAI_API_KEY"] = api_key
    
    # Make sure we're using the standard OpenAI API, not Vocareum
    if os.environ.get("OPENAI_API_BASE"):
        del os.environ["OPENAI_API_BASE"]

def generate_listings(matching_service: MatchingService, num_listings: int = 10) -> None:
    """Generate and store property listings."""
    print(f"Generating {num_listings} property listings...")
    listings = matching_service.generate_and_store_listings(num_listings)
    print(f"Generated {len(listings)} listings.")
    
    # Print a sample listing
    if listings:
        print("\nSample listing:")
        listing = listings[0]
        print(f"Neighborhood: {listing.neighborhood}")
        print(f"Price: {listing.price}")
        print(f"Bedrooms: {listing.bedrooms}")
        print(f"Bathrooms: {listing.bathrooms}")
        print(f"House Size: {listing.house_size}")
        print(f"Description: {listing.description[:100]}...")

def get_buyer_preferences() -> List[str]:
    """Collect buyer preferences through a series of questions."""
    questions = [
        BuyerPreferenceQuestion(
            question_text="How big do you want your house to be?",
            question_type="open"
        ),
        BuyerPreferenceQuestion(
            question_text="What are 3 most important things for you in choosing this property?",
            question_type="open"
        ),
        BuyerPreferenceQuestion(
            question_text="Which amenities would you like?",
            question_type="open"
        ),
        BuyerPreferenceQuestion(
            question_text="Which transportation options are important to you?",
            question_type="open"
        ),
        BuyerPreferenceQuestion(
            question_text="How urban do you want your neighborhood to be?",
            question_type="open"
        ),
        BuyerPreferenceQuestion(
            question_text="How much are you willing to pay?",
            question_type="open"
        )
    ]
    
    answers = []
    print("\nPlease answer the following questions to help us find your perfect home:")
    for i, question in enumerate(questions):
        print(f"\n{i+1}. {question.question_text}")
        answer = input("Your answer: ")
        answers.append(answer)
    
    return answers

def load_sample_preferences() -> List[str]:
    """Load sample buyer preferences for demonstration."""
    return [
        "A comfortable three-bedroom house with a spacious kitchen and a cozy living room.",
        "A quiet neighborhood, good local schools, and convenient shopping options.",
        "A backyard for gardening, a two-car garage, and a modern, energy-efficient heating system.",
        "Easy access to a reliable bus line, proximity to a major highway, and bike-friendly roads.",
        "A balance between suburban tranquility and access to urban amenities like restaurants and theaters.",
        "Maximum price of $900,000. Cannot exceed this budget under any circumstances."
    ]

def main():
    """Main application entry point."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="HomeMatch: Personalized Real Estate Matching")
    parser.add_argument("--generate", type=int, help="Generate n new property listings")
    parser.add_argument("--sample", action="store_true", help="Use sample buyer preferences (demo mode)")
    args = parser.parse_args()
    
    # Set up the OpenAI API key
    setup_api_key()
    
    # Initialize services
    print("Initializing HomeMatch services...")
    llm_service = LLMService()
    
    # Make sure data directory exists
    data_dir = "HomeMatch/data/db"
    os.makedirs(data_dir, exist_ok=True)
    print(f"Using database directory: {os.path.abspath(data_dir)}")
    
    vector_db_service = VectorDBService(persist_directory=data_dir)
    matching_service = MatchingService(llm_service, vector_db_service)
    
    # Check if we should generate new listings
    if args.generate:
        generate_listings(matching_service, args.generate)
    
    # Ensure we have listings in the database
    listings = vector_db_service.get_all_listings()
    if not listings:
        print("No listings found in the database. Generating 10 sample listings...")
        generate_listings(matching_service, 10)
    else:
        print(f"Found {len(listings)} listings in the database.")
    
    # Get buyer preferences
    if args.sample:
        print("\nUsing sample buyer preferences for demonstration.")
        preference_texts = load_sample_preferences()
        print("\nSample preferences:")
        for i, pref in enumerate(preference_texts):
            print(f"{i+1}. {pref}")
    else:
        preference_texts = get_buyer_preferences()
    
    # Find and personalize matches
    print("\nFinding matches based on your preferences...")
    matches = matching_service.match_and_personalize(preference_texts)
    
    # Display results
    result_text = matching_service.format_results_for_display(matches)
    print("\n" + result_text)
    
    # Save results to file
    result_file = "HomeMatch/data/results.txt"
    os.makedirs(os.path.dirname(result_file), exist_ok=True)
    with open(result_file, "w") as f:
        f.write("Buyer Preferences:\n")
        for i, pref in enumerate(preference_texts):
            f.write(f"{i+1}. {pref}\n")
        f.write("\n" + result_text)
    print(f"\nResults saved to {result_file}")

if __name__ == "__main__":
    main()
