# HomeMatch Price Filtering Process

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
