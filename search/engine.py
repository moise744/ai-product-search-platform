import re
from typing import List, Dict, Any
from django.db.models import Q
from catalog.models import Product
from .embeddings import EmbeddingService
from .vector_store import VectorStore

class SearchEngine:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        
        # Simple synonym dictionary (in production, this would be a DB table or ElasticSearch synonym graph)
        self.synonyms = {
            "smartphone": "phone",
            "cellphone": "phone",
            "kicks": "sneakers",
            "notebook": "laptop",
            "pc": "computer"
        }

    def _apply_synonyms(self, query: str) -> str:
        words = query.lower().split()
        for i, word in enumerate(words):
            if word in self.synonyms:
                words[i] = self.synonyms[word]
        return " ".join(words)

    def _parse_nl_query(self, query: str) -> Dict[str, Any]:
        """
        Advanced Feature: Natural Language Queries
        Extracts price constraints from queries like "laptops under $1000"
        """
        filters = {}
        price_match = re.search(r'(under|less than|below)\s*\$?(\d+)', query.lower())
        if price_match:
            try:
                filters["price"] = {"$lte": float(price_match.group(2))}
                # Remove the constraint from the semantic query so it doesn't skew results
                query = re.sub(r'(under|less than|below)\s*\$?(\d+)', '', query.lower())
            except ValueError:
                pass
        return query, filters

    def keyword_search(self, query: str, top_k: int = 10) -> List[Dict]:
        """
        Standard SQL ILIKE search with typo tolerance via ORM (icontains)
        """
        query = self._apply_synonyms(query)
        
        # Basic typo tolerance: split words and do an OR search
        words = query.split()
        q_obj = Q()
        for word in words:
            if len(word) > 2: # Ignore tiny words
                q_obj |= Q(name__icontains=word) | Q(description__icontains=word)
                
        products = Product.objects.filter(q_obj).order_by('-rating')[:top_k]
        
        return [
            {
                "id": p.id,
                "name": p.name,
                "price": p.price,
                "rating": p.rating,
                "score": 1.0 # Static score for SQL
            } for p in products
        ]

    def semantic_search(self, query: str, top_k: int = 10) -> List[Dict]:
        """
        Vector search using ChromaDB
        """
        query, filters = self._parse_nl_query(query)
        query = self._apply_synonyms(query)
        
        query_vector = self.embedding_service.generate_embedding(query)
        results = self.vector_store.search(query_vector, top_k=top_k, filters=filters if filters else None)
        
        formatted_results = []
        if results and results.get('ids') and len(results['ids'][0]) > 0:
            for idx in range(len(results['ids'][0])):
                meta = results['metadatas'][0][idx]
                dist = results['distances'][0][idx]
                
                formatted_results.append({
                    "id": meta['product_id'],
                    "name": meta['name'],
                    "price": meta['price'],
                    "rating": meta['rating'],
                    # Convert distance to a similarity score (Chroma returns distance for L2/Cosine)
                    "score": 1.0 / (1.0 + dist)
                })
        return formatted_results

    def hybrid_search(self, query: str, top_k: int = 10) -> List[Dict]:
        """
        Combines keyword and semantic search using Reciprocal Rank Fusion (RRF)
        """
        keyword_results = self.keyword_search(query, top_k=top_k*2)
        semantic_results = self.semantic_search(query, top_k=top_k*2)
        
        # Reciprocal Rank Fusion implementation
        rrf_scores = {}
        
        # Give higher weight to semantic for natural language, but keyword still provides exact matches
        for rank, item in enumerate(keyword_results):
            rrf_scores[item['id']] = rrf_scores.get(item['id'], 0.0) + (1.0 / (60 + rank))
            
        for rank, item in enumerate(semantic_results):
            # Semantic weight multiplier (x 1.5) as requested to prioritize intent
            rrf_scores[item['id']] = rrf_scores.get(item['id'], 0.0) + (1.5 / (60 + rank))
            
        # Combine all items to fetch their data
        all_items = {item['id']: item for item in keyword_results + semantic_results}
        
        # Sort by RRF score
        sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)[:top_k]
        
        final_results = []
        for pid in sorted_ids:
            item = all_items[pid]
            item['rrf_score'] = rrf_scores[pid]
            final_results.append(item)
            
        return final_results
