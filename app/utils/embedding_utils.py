# Utility functions for generating and working with embeddings

import os
import numpy as np
from typing import List, Dict, Any, Union, Optional
from sentence_transformers import SentenceTransformer

class EmbeddingUtils:
    """Utility class for generating and working with embeddings."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding utilities.
        
        Args:
            model_name: The name of the sentence transformer model to use
        """
        self.model = SentenceTransformer(model_name)
    
    def generate_embedding(self, text: Union[str, List[str]]) -> np.ndarray:
        """
        Generate embeddings for the given text or list of texts.
        
        Args:
            text: Text or list of texts to embed
            
        Returns:
            Numpy array of embeddings
        """
        return self.model.encode(text)
    
    @staticmethod
    def cosine_similarity(embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate the cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Cosine similarity score (higher is more similar)
        """
        # Ensure the embeddings are normalized
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        embedding1_norm = embedding1 / norm1
        embedding2_norm = embedding2 / norm2
        
        return np.dot(embedding1_norm, embedding2_norm)
    
    @staticmethod
    def euclidean_distance(embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate the Euclidean distance between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Euclidean distance (lower is more similar)
        """
        return np.linalg.norm(embedding1 - embedding2)
    
    def find_most_similar(self, query_embedding: np.ndarray, 
                         candidate_embeddings: List[np.ndarray], 
                         n_results: int = 5,
                         use_distance: bool = False) -> List[Dict[str, Any]]:
        """
        Find the most similar embeddings to a query embedding.
        
        Args:
            query_embedding: The query embedding to find matches for
            candidate_embeddings: List of candidate embeddings to compare against
            n_results: Number of results to return
            use_distance: If True, use Euclidean distance; if False, use cosine similarity
            
        Returns:
            List of dictionaries with indices and similarity scores
        """
        similarities = []
        
        for i, candidate in enumerate(candidate_embeddings):
            if use_distance:
                # Lower distance = more similar
                score = self.euclidean_distance(query_embedding, candidate)
                similarities.append({"index": i, "score": score})
            else:
                # Higher similarity = more similar
                score = self.cosine_similarity(query_embedding, candidate)
                similarities.append({"index": i, "score": score})
        
        # Sort based on similarity measure (ascending for distance, descending for similarity)
        if use_distance:
            similarities.sort(key=lambda x: x["score"])
        else:
            similarities.sort(key=lambda x: x["score"], reverse=True)
        
        # Return top n results
        return similarities[:n_results]
