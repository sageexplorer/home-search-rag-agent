# HomeMatch Data Flow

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
