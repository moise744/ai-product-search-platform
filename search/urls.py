from django.urls import path
from .views import ProductSearchView, RecommendationView

urlpatterns = [
    path('query/', ProductSearchView.as_view(), name='product-search'),
    path('recommend/<str:type>/', RecommendationView.as_view(), name='product-recommend'),
]
