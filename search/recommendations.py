from typing import List, Dict
from django.db.models import Count
from catalog.models import Product
from analytics.models import UserBehavior
from .vector_store import VectorStore

class RecommendationEngine:
    def __init__(self):
        self.vector_store = VectorStore()

    def get_similar_products(self, product_id: int, top_k: int = 5) -> List[Dict]:
        """
        Content-Based Filtering: Finds items with similar embeddings in ChromaDB.
        """
        # In a real system, we might query Postgres for the product to ensure it exists,
        # but ChromaDB allows querying by ID to get the embedding, or we can just fetch the
        # embedding from Chroma and then search.
        
        # We need the vector of the current product to find similar ones.
        result = self.vector_store.collection.get(
            ids=[str(product_id)],
            include=['embeddings']
        )
        
        if not result or not result['embeddings']:
            return []
            
        product_vector = result['embeddings'][0]
        
        # Search for similar vectors
        similar = self.vector_store.search(product_vector, top_k=top_k + 1) # +1 because it will return itself
        
        formatted = []
        if similar and similar.get('ids'):
            for idx in range(len(similar['ids'][0])):
                meta = similar['metadatas'][0][idx]
                dist = similar['distances'][0][idx]
                
                if str(meta['product_id']) == str(product_id):
                    continue # Skip the product itself
                    
                formatted.append({
                    "id": meta['product_id'],
                    "name": meta['name'],
                    "price": meta['price'],
                    "rating": meta['rating'],
                    "similarity_score": 1.0 / (1.0 + dist)
                })
        return formatted[:top_k]

    def get_frequently_viewed_together(self, product_id: int, top_k: int = 5) -> List[Dict]:
        """
        Collaborative Filtering (Item-Item): Users who viewed X also viewed Y.
        Calculated dynamically from UserBehavior.
        """
        # Find all session_ids where this product was viewed
        sessions = UserBehavior.objects.filter(
            product_id=product_id, 
            action_type='view'
        ).values_list('session_id', flat=True).distinct()
        
        if not sessions:
            return []
            
        # Find other products viewed in those same sessions
        frequent_products = UserBehavior.objects.filter(
            session_id__in=sessions,
            action_type='view'
        ).exclude(
            product_id=product_id
        ).values('product_id', 'product__name', 'product__price').annotate(
            view_count=Count('id')
        ).order_by('-view_count')[:top_k]
        
        return [
            {
                "id": item['product_id'],
                "name": item['product__name'],
                "price": float(item['product__price']) if item['product__price'] else 0.0,
                "co_views": item['view_count']
            } for item in frequent_products
        ]

    def get_personalized_recommendations(self, user_id: str, top_k: int = 10) -> List[Dict]:
        """
        Personalized Recommendations based on past purchases/views.
        """
        # 1. Get recent interactions
        recent_interactions = UserBehavior.objects.filter(
            user_profile__user_id=user_id
        ).order_by('-timestamp')[:20]
        
        if not recent_interactions.exists():
            # Fallback to globally popular items
            return self._get_popular_products(top_k)
            
        # 2. Extract product IDs the user likes
        interacted_product_ids = [str(interaction.product_id) for interaction in recent_interactions if interaction.product_id]
        
        if not interacted_product_ids:
             return self._get_popular_products(top_k)
             
        # 3. Fetch their embeddings
        vectors = self.vector_store.collection.get(
            ids=list(set(interacted_product_ids)),
            include=['embeddings']
        )
        
        if not vectors or not vectors['embeddings']:
            return self._get_popular_products(top_k)
            
        # 4. Create an average user profile vector
        import numpy as np
        user_profile_vector = np.mean(vectors['embeddings'], axis=0).tolist()
        
        # 5. Search ChromaDB using the average profile vector
        recommendations = self.vector_store.search(user_profile_vector, top_k=top_k + len(interacted_product_ids))
        
        formatted = []
        if recommendations and recommendations.get('ids'):
            for idx in range(len(recommendations['ids'][0])):
                meta = recommendations['metadatas'][0][idx]
                pid = str(meta['product_id'])
                
                # Exclude items the user has already interacted with
                if pid in interacted_product_ids:
                    continue
                    
                formatted.append({
                    "id": meta['product_id'],
                    "name": meta['name'],
                    "price": meta['price'],
                    "rating": meta['rating'],
                    "reason": "Based on your recent activity"
                })
        return formatted[:top_k]

    def _get_popular_products(self, top_k: int) -> List[Dict]:
        products = Product.objects.order_by('-rating', '-inventory_count')[:top_k]
        return [
            {
                "id": p.id,
                "name": p.name,
                "price": p.price,
                "rating": p.rating,
                "reason": "Popular right now"
            } for p in products
        ]
