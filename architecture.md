# HomeMatch Architecture Diagrams

## Class Structure

```mermaid
classDiagram
    class Listing {
        +String neighborhood
        +String price
        +int bedrooms
        +float bathrooms
        +String house_size
        +String description
        +String neighborhood_description
        +List~String~ features
        +to_dict()
        +from_dict(data)
        +get_embedding_text()
    }

    class BuyerPreference {
        +int min_bedrooms
        +int max_bedrooms
        +float min_bathrooms
        +float max_bathrooms
        +float min_price
        +float max_price
        +int min_size
        +int max_size
        +List~String~ preferred_neighborhoods
        +List~String~ preferred_features
        +String housing_size_description
        +String important_features
        +String desired_amenities
        +String transportation_preferences
        +String neighborhood_preferences
        +List~String~ raw_preferences
        +to_dict()
        +from_dict(data)
        +get_embedding_text()
    }

    class LLMService {
        -LLM llm
        -PydanticOutputParser listing_parser
        -PydanticOutputParser preference_parser
        +generate_listings(num_listings)
        +parse_buyer_preferences(preference_texts)
        +augment_listing_description(listing, preferences)
        -_parse_listing_text(listing_text)
    }

    class VectorDBService {
        -ChromaDB client
        -Collection collection
        -SentenceTransformer embedding_model
        +generate_embedding(text)
        +add_listing(listing, listing_id)
        +add_listings(listings)
        +search_listings(preferences, n_results)
        +filter_and_search_listings(preferences, n_results)
        +get_all_listings()
        +clear_collection()
        -_parse_price(price_str)
        -_passes_filters(listing, preferences)
        -_convert_metadata_for_chroma(metadata)
        -_convert_chroma_to_listing(metadata)
    }

    class MatchingService {
        -LLMService llm_service
        -VectorDBService vector_db_service
        +generate_and_store_listings(num_listings, save_to_file)
        +load_listings_from_file(file_path)
        +parse_buyer_preferences(preference_texts)
        +find_matching_listings(preferences, n_results, apply_filters)
        +personalize_listing_descriptions(matches, preferences)
        +match_and_personalize(preference_texts, n_results)
        +format_results_for_display(matches)
        -_save_listings_to_file(listings, file_path)
    }

    class CustomLLMChain {
        -LLM llm
        -PromptTemplate prompt
        +run(kwargs)
    }

    Listing --o VectorDBService : stored in
    BuyerPreference --o VectorDBService : used for search
    LLMService --o MatchingService : uses
    VectorDBService --o MatchingService : uses
    CustomLLMChain --* LLMService : uses
```

## Application Flow

```mermaid
flowchart TD
    A[Start] --> B[Initialize Services]
    B --> C{Generate New Listings?}
    C -->|Yes| D[Generate Listings with LLM]
    C -->|No| E[Load Existing Listings]
    D --> F[Store Listings in VectorDB]
    E --> G[Parse Buyer Preferences]
    F --> G
    G --> H[Search for Matching Listings]
    H --> I[Apply Price and Feature Filters]
    I --> J{Matches Found?}
    J -->|Yes| K[Personalize Descriptions]
    J -->|No| L[Show Closest Match with Warning]
    K --> M[Display Results]
    L --> M
    M --> N[End]

    subgraph "LLM Service"
    D
    G
    K
    end

    subgraph "Vector DB Service"
    F
    H
    I
    end

    subgraph "Matching Service"
    C
    E
    J
    L
    M
    end
```

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant App as home_match_app.py
    participant MatchingService
    participant LLMService
    participant VectorDBService
    participant ChromaDB
    
    User->>App: Run with preferences
    App->>MatchingService: Initialize
    MatchingService->>LLMService: Initialize
    MatchingService->>VectorDBService: Initialize
    VectorDBService->>ChromaDB: Connect to database
    
    App->>MatchingService: match_and_personalize(preferences)
    MatchingService->>LLMService: parse_buyer_preferences(texts)
    LLMService-->>MatchingService: BuyerPreference object
    
    MatchingService->>VectorDBService: find_matching_listings(preferences)
    VectorDBService->>ChromaDB: query(embedding)
    ChromaDB-->>VectorDBService: results
    VectorDBService->>VectorDBService: _passes_filters(listing, preferences)
    VectorDBService-->>MatchingService: filtered matches
    
    MatchingService->>LLMService: augment_listing_description(listing, preferences)
    LLMService-->>MatchingService: personalized descriptions
    
    MatchingService->>MatchingService: format_results_for_display(matches)
    MatchingService-->>App: formatted results
    App-->>User: Display results
```

## Price Filtering Process

```mermaid
flowchart LR
    A[User Preference] -->|"Price less than $900,000"| B[Extract Price Constraint]
    B -->|"max_price = 900000"| C[Retrieve Listings]
    C --> D{For each listing}
    D -->|Price string "$1,200,000"| E[Parse Price]
    E -->|1200000| F{Price <= Max?}
    F -->|No| G[Reject Listing]
    F -->|Yes| H[Include Listing]
    G --> I[Next Listing]
    H --> I
    I --> D
    D -->|All processed| J[Sort by Similarity]
    J --> K[Return Top Matches]
```

These diagrams provide a comprehensive visualization of the HomeMatch architecture, showing how the different components interact and the flow of data through the system.
