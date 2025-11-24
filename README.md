# HomeMatch

HomeMatch is an innovative real estate application that personalizes property listings to match buyer preferences using Large Language Models (LLMs) and vector databases. It transforms standard listings into personalized narratives that resonate with each buyer's unique preferences and needs.

## Overview

In today's competitive real estate market, personalization is key to helping buyers find their perfect home. HomeMatch leverages the power of AI to:

1. Generate and store real estate property listings with rich details
2. Understand buyer preferences through natural language
3. Perform semantic search to match properties with buyer needs
4. Personalize listing descriptions to highlight aspects most relevant to each buyer
5. Filter listings based on price constraints and other preferences

## Features

- **LLM-Generated Listings**: Creates diverse and realistic property listings with neighborhood descriptions and features
- **Semantic Search**: Uses vector embeddings to find properties that best match buyer preferences
- **Natural Language Understanding**: Processes buyer preferences in natural language
- **Personalized Descriptions**: Tailors listing descriptions to emphasize features that matter most to each buyer
- **Price Filtering**: Strictly enforces budget constraints in property searches
- **Structured Data Models**: Clean Pydantic models for property listings and buyer preferences
- **Fallback Mechanism**: Provides the best available options when exact matches aren't found

## Recent Updates

- **Price Constraint Handling**: Added strict filtering to respect price constraints like "Maximum price of $900,000"
- **Custom Listing Tool**: New script to add affordable listings to the database
- **Improved Error Handling**: Better handling of edge cases and data conversion
- **Enhanced Logging**: Detailed debug output for understanding the matching process
- **ChatOpenAI Integration**: Updated to use modern chat model endpoints
- **Fixed Import Issues**: Custom implementation for better compatibility
- **Added .gitignore**: Comprehensive Git ignore rules for the project

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository
```
git clone https://github.com/your-username/homematch.git
cd HomeMatch
```

2. Install the required dependencies
```
pip install -r requirements.txt
```

3. Set up your OpenAI API key in a `.env` file in the project root:
```
OPENAI_API_KEY=your-api-key-here
```

## Project Structure

```
HomeMatch/
│
├── app/                  # Main application code
│   ├── __init__.py
│   ├── main.py           # Main application logic
│   ├── models/           # Data models
│   │   ├── __init__.py
│   │   ├── listing.py    # Property listing model
│   │   └── preference.py # Buyer preference model
│   │
│   ├── services/         # Core services
│   │   ├── __init__.py
│   │   ├── llm_service.py        # LLM generation and interaction
│   │   ├── vector_db_service.py  # Vector database interactions
│   │   └── matching_service.py   # Matching logic
│   │
│   └── utils/            # Utility functions
│       ├── __init__.py
│       └── embedding_utils.py    # Embedding generation utilities
│
├── data/                 # Generated and static data
│   ├── db/               # Vector database persistence
│   ├── listings.json     # Generated property listings
│   └── results.txt       # Saved search results
│
├── notebooks/            # Optional Jupyter notebooks for development
│
├── .env                  # Environment variables (add to .gitignore)
├── .env.example          # Template for environment variables
├── .gitignore            # Git ignore rules
├── add_custom_listing.py # Script to add custom affordable listings
├── diagrams/            # System architecture diagrams
│   ├── class_diagram.md  # Class structure
│   ├── flow_diagram.md   # Application flow
│   ├── sequence_diagram.md # Data flow sequence
│   └── price_filtering.md # Price filtering process
├── home_match_app.py     # Application entry point
└── README.md             # Project documentation
```

## Architecture

The HomeMatch application architecture is visualized in the `diagrams/` directory using Mermaid diagrams:

1. **[Comprehensive Architecture](diagrams/architecture_diagram.md)** - Complete system overview with styled components
2. **[Class Structure](diagrams/class_diagram.md)** - Shows the relationships between the main classes
3. **[Application Flow](diagrams/flow_diagram.md)** - Visualizes the user journey and processing steps
4. **[Data Flow](diagrams/sequence_diagram.md)** - Sequence diagram showing how data moves between components
5. **[Price Filtering Process](diagrams/price_filtering.md)** - Detailed flow of how budget constraints are applied

These diagrams provide a comprehensive overview of how HomeMatch works internally, making it easier to understand and extend the application. Each diagram is in its own file to ensure proper rendering in GitHub and other Markdown viewers.

The comprehensive architecture diagram provides a complete visual overview of the system with:
- Color-coded components by type (services, databases, processes)
- Subgraphs for key functional areas
- Detailed flow of information through the system
- Relationships between all components

## Usage

### Basic Usage

Run the application with sample buyer preferences:
```
python home_match_app.py --sample
```

This will:
1. Initialize the necessary services
2. Generate property listings if none exist
3. Use sample buyer preferences (including price constraints)
4. Find and display matching listings

### Generate New Listings

Generate a specific number of new listings:
```
python home_match_app.py --generate 15
```

### Add a Custom Affordable Listing

Add a custom listing under $900k to your database:
```
python add_custom_listing.py
```

This script creates a listing priced at $850,000 and adds it to the database, allowing you to test price filtering functionality.

### Interactive Mode

Run the application in interactive mode to input your own preferences:
```
python home_match_app.py
```

You will be prompted to answer questions about your property preferences:
1. How big you want your house to be
2. Most important factors in choosing a property
3. Desired amenities
4. Transportation preferences
5. Preferred neighborhood characteristics
6. Budget constraints

## Price Filtering

The application now strictly enforces price constraints in search preferences:

1. When you include a phrase like "Maximum price of $900,000" in your preferences, HomeMatch will:
   - Parse this constraint into a numeric value
   - Filter out all listings above your budget
   - Only show properties that match your price constraint

2. If no listings match your budget, the system will:
   - Show the cheapest available option
   - Indicate that it exceeds your budget
   - Allow you to see what's closest to your price range

## Example Output

```
--- HomeMatch Results ---

Match #1 (Similarity: 0.88)
Neighborhood: Affordable Heights
Price: $850,000
Bedrooms: 3
Bathrooms: 2.5
House Size: 2,200 sqft

Personalized Description:
This charming three-bedroom home in Affordable Heights offers the perfect blend of comfort and convenience you're looking for. The open floor plan creates a spacious feel throughout, with the renovated kitchen featuring modern stainless steel appliances that any home chef would appreciate. Beautiful hardwood floors run throughout the house, adding warmth and character. The spacious living room opens directly to a beautifully landscaped backyard—perfect for the gardening space you desired. With 2.5 bathrooms and a primary bedroom featuring a walk-in closet, this 2,200 sqft home provides ample space for your needs while staying within your $900,000 budget.

Neighborhood Description:
Affordable Heights is a family-friendly neighborhood with excellent schools and parks. It offers a perfect balance of suburban tranquility and urban convenience with shopping centers and restaurants just minutes away.

Features: Open floor plan, Renovated kitchen, Hardwood floors, Landscaped backyard, Walk-in closet

```

## Extending the Project

### Adding New Features

To add features to the application:
1. Modify the appropriate service classes in `app/services/`
2. Update models in `app/models/` if needed
3. Implement any necessary utility functions in `app/utils/`
4. Update the main application flow in `app/main.py`

### Adding Custom Listings

You can modify the `add_custom_listing.py` script to create listings with specific attributes:

1. Open the script and change the parameters in the `Listing` constructor
2. Run the script again to add your customized listing
3. Test the search with `python home_match_app.py --sample`



## Troubleshooting

### Common Issues

1. **No OpenAI API Key**: Ensure your API key is correctly set in the `.env` file
2. **No Matches Found**: Try adding more affordable listings with `add_custom_listing.py`
3. **Import Errors**: Make sure you've installed all dependencies with `pip install -r requirements.txt`

### Debugging

Enable detailed logging by setting the appropriate environment variable:
```
export DEBUG_LEVEL=DEBUG
```

## Credits

This project was developed as part of the Udacity AI-powered Agentic Workflows course.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
