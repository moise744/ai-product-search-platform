from django.contrib import admin
from .models import Category, Brand, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'created_at')
    search_fields = ('name',)

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'price', 'rating', 'inventory_count')
    list_filter = ('category', 'brand', 'rating')
    search_fields = ('name', 'description')
    
    # Simple dashboard metric for products
    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context=extra_context)
        try:
            qs = response.context_data['cl'].queryset
            metrics = {
                'total_products': qs.count(),
                'low_inventory': qs.filter(inventory_count__lt=10).count(),
                'avg_price': sum(list(qs.values_list('price', flat=True))) / max(1, qs.count()),
            }
            response.context_data['summary_metrics'] = metrics
        except (AttributeError, KeyError):
            pass
        return response
