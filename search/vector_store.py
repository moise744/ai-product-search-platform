import os
import chromadb
from chromadb.config import Settings
from django.conf import settings
from typing import List, Dict, Any

class VectorStore:
    def __init__(self, collection_name='products'):
        # Step 4: Store Vectors
        # We initialize ChromaDB in persistent mode
        db_path = os.path.join(settings.BASE_DIR, 'chroma_db')
        self.client = chromadb.PersistentClient(path=db_path)
        
        # We use cosine similarity as requested by the prompt
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_products(self, product_ids: List[str], embeddings: List[List[float]], metadatas: List[Dict[str, Any]]):
        """
        Step 5: Store Metadata alongside vectors
        """
        self.collection.add(
            ids=product_ids,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def search(self, query_embedding: List[float], top_k: int = 10, filters: Dict[str, Any] = None) -> Dict:
        """
        Similarity Search: Returns the nearest neighbors based on Cosine Similarity.
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filters,
            include=['metadatas', 'distances']
        )
        return results
