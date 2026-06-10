import time
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .engine import SearchEngine
from .recommendations import RecommendationEngine
from analytics.models import SearchHistory

class ProductSearchView(APIView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.engine = SearchEngine()

    def get(self, request):
        query = request.query_params.get('q', '')
        search_type = request.query_params.get('type', 'hybrid') # keyword, semantic, hybrid
        
        if not query:
            return Response({"error": "Missing 'q' parameter"}, status=status.HTTP_400_BAD_REQUEST)
            
        start_time = time.time()
        
        try:
            if search_type == 'keyword':
                results = self.engine.keyword_search(query)
            elif search_type == 'semantic':
                results = self.engine.semantic_search(query)
            else: # default to hybrid
                results = self.engine.hybrid_search(query)
                
            latency_ms = int((time.time() - start_time) * 1000)
            
            # Log Analytics
            # Note: In production this should be async (e.g. Celery) so it doesn't block the response
            SearchHistory.objects.create(
                query=query,
                results_count=len(results),
                latency_ms=latency_ms,
                is_hybrid=(search_type == 'hybrid')
            )
            
            return Response({
                "query": query,
                "type": search_type,
                "latency_ms": latency_ms,
                "count": len(results),
                "results": results
            })
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class RecommendationView(APIView):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.engine = RecommendationEngine()

    def get(self, request, type):
        try:
            if type == 'similar':
                product_id = request.query_params.get('product_id')
                if not product_id:
                    return Response({"error": "Missing product_id"}, status=400)
                results = self.engine.get_similar_products(int(product_id))
                
            elif type == 'frequently_viewed':
                product_id = request.query_params.get('product_id')
                if not product_id:
                    return Response({"error": "Missing product_id"}, status=400)
                results = self.engine.get_frequently_viewed_together(int(product_id))
                
            elif type == 'personalized':
                user_id = request.query_params.get('user_id')
                if not user_id:
                    return Response({"error": "Missing user_id"}, status=400)
                results = self.engine.get_personalized_recommendations(user_id)
                
            else:
                return Response({"error": "Invalid recommendation type"}, status=400)
                
            return Response({"type": type, "results": results})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
