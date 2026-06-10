import pandas as pd
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Product, Category, Brand
from .serializers import ProductSerializer, CategorySerializer, BrandSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    @action(detail=False, methods=['post'])
    def bulk_upload(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            if file.name.endswith('.csv'):
                df = pd.read_csv(file)
            elif file.name.endswith('.xlsx') or file.name.endswith('.xls'):
                df = pd.read_excel(file)
            else:
                return Response({"error": "Unsupported file format"}, status=status.HTTP_400_BAD_REQUEST)
            
            # Simple implementation for demo purposes
            created_count = 0
            for index, row in df.iterrows():
                # Get or create Category and Brand
                category_name = row.get('category')
                brand_name = row.get('brand')
                
                category = None
                if pd.notna(category_name):
                    category, _ = Category.objects.get_or_create(name=category_name)
                    
                brand = None
                if pd.notna(brand_name):
                    brand, _ = Brand.objects.get_or_create(name=brand_name)
                
                Product.objects.create(
                    name=row.get('name', 'Unknown'),
                    description=row.get('description', ''),
                    price=row.get('price', 0.0),
                    category=category,
                    brand=brand,
                    inventory_count=row.get('inventory', 0)
                )
                created_count += 1
                
            return Response({"message": f"Successfully uploaded {created_count} products."}, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
