# HomeMatch Application Flow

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
