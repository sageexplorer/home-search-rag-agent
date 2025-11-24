# HomeMatch Class Structure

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
