# HomeMatch System Architecture

```mermaid
graph TB
    %% Main Nodes
    User[User with Preferences]
    App[HomeMatch Application]
    MatchingService[Matching Service]
    LLMService[LLM Service]
    VectorDBService[Vector DB Service]
    ChromaDB[(ChromaDB)]
    ListingGen[Listing Generator]
    PrefParser[Preference Parser]
    PersonalizeDesc[Description Personalizer]
    Results[Personalized Results]

    %% Data Nodes
    Listings[(Property Listings)]
    Preferences[(Buyer Preferences)]
    
    %% Flow Connections
    User -->|Inputs Preferences| App
    App -->|Initialize Services| MatchingService
    MatchingService -->|Create/Use| LLMService
    MatchingService -->|Create/Use| VectorDBService
    VectorDBService -->|Connect to| ChromaDB
    
    %% LLM Service Operations
    LLMService -->|Generate| ListingGen
    LLMService -->|Parse| PrefParser
    LLMService -->|Personalize| PersonalizeDesc
    
    %% Data Flows
    ListingGen -->|Store Listings| Listings
    Listings -->|Add To| ChromaDB
    User -->|Express| Preferences
    Preferences -->|Extract Price Constraints| PrefParser
    
    %% Matching Flow
    Preferences -->|Query| VectorDBService
    VectorDBService -->|Semantic Search| ChromaDB
    ChromaDB -->|Return Matches| VectorDBService
    VectorDBService -->|Apply Price Filter| VectorDBService
    VectorDBService -->|Return Filtered Matches| MatchingService
    MatchingService -->|Request Personalization| LLMService
    PersonalizeDesc -->|Generate Narratives| Results
    MatchingService -->|Format| Results
    Results -->|Display To| User

    %% Price Filtering Process
    subgraph "Price Filtering Process"
        PriceExtract[Extract Price Constraint]
        PriceRetrieve[Retrieve All Listings]
        PriceCheck{Check Price <= Budget?}
        PriceInclude[Include Listing]
        PriceReject[Reject Listing]
        PriceSort[Sort by Similarity]
        
        PriceExtract --> PriceRetrieve
        PriceRetrieve --> PriceCheck
        PriceCheck -->|Yes| PriceInclude
        PriceCheck -->|No| PriceReject
        PriceInclude --> PriceSort
        PriceReject --> PriceSort
    end
    
    %% Data Models
    subgraph "Data Models"
        ListingModel[Listing Model]
        PreferenceModel[Preference Model]
        
        ListingModel -->|Properties| ListingModel
        PreferenceModel -->|Constraints| PreferenceModel
    end

    %% Core Services
    subgraph "Core Services"
        LLMS[LLM Integration]
        VectorS[Vector Search]
        MatchingS[Result Matching]
        
        LLMS --> VectorS
        VectorS --> MatchingS
    end

    %% Styling
    classDef service fill:#f96,stroke:#333,stroke-width:2px;
    classDef database fill:#6c9,stroke:#333,stroke-width:2px;
    classDef user fill:#9cf,stroke:#333,stroke-width:2px;
    classDef process fill:#fcf,stroke:#333,stroke-width:1px;
    classDef model fill:#ff9,stroke:#333,stroke-width:1px;
    
    class MatchingService,LLMService,VectorDBService service;
    class ChromaDB,Listings,Preferences database;
    class User,App,Results user;
    class ListingGen,PrefParser,PersonalizeDesc,PriceExtract,PriceRetrieve,PriceCheck,PriceInclude,PriceReject,PriceSort process;
    class ListingModel,PreferenceModel,LLMS,VectorS,MatchingS model;
```

## Detailed Components

### Services

- **MatchingService**: Coordinates between LLM and vector database to find and personalize listings
- **LLMService**: Handles interaction with the language model for generation and personalization
- **VectorDBService**: Manages the vector database for semantic search and filtering

### Data Models

- **Listing**: Property details including price, bedrooms, features, descriptions
- **BuyerPreference**: Structured buyer requirements with price constraints and preferences

### Core Processes

1. **Listing Generation**: Creates diverse property listings with LLM
2. **Preference Parsing**: Extracts structured constraints from natural language
3. **Vector Search**: Finds semantically similar listings based on preferences
4. **Price Filtering**: Strictly enforces budget constraints
5. **Description Personalization**: Tailors property descriptions to highlight relevant features

### Data Flow

1. User inputs preferences including price constraints
2. System extracts structured constraints using LLM
3. Vector database performs semantic similarity search
4. Price and feature filters applied to candidate matches
5. Personalized descriptions generated for final matches
6. Results displayed to user with tailored information
