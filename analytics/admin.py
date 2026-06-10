from django.contrib import admin
from .models import UserProfile, UserBehavior, SearchHistory

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'created_at')
    search_fields = ('user_id',)

@admin.register(UserBehavior)
class UserBehaviorAdmin(admin.ModelAdmin):
    list_display = ('action_type', 'get_product_name', 'session_id', 'timestamp')
    list_filter = ('action_type', 'timestamp')
    search_fields = ('session_id', 'product__name')

    def get_product_name(self, obj):
        return obj.product.name if obj.product else "N/A"
    get_product_name.short_description = 'Product'

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('query', 'results_count', 'latency_ms', 'is_hybrid', 'timestamp')
    list_filter = ('is_hybrid', 'timestamp')
    search_fields = ('query', 'session_id')
    readonly_fields = ('query', 'results_count', 'latency_ms', 'is_hybrid', 'session_id', 'user_profile')

    # This creates a pseudo-dashboard by aggregating data for the admin list view
    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context=extra_context)
        
        try:
            qs = response.context_data['cl'].queryset
            # Simple metrics for the dashboard
            metrics = {
                'total_searches': qs.count(),
                'avg_latency': sum(list(qs.values_list('latency_ms', flat=True))) / max(1, qs.count()),
                'zero_results': qs.filter(results_count=0).count(),
            }
            response.context_data['summary_metrics'] = metrics
        except (AttributeError, KeyError):
            pass
            
        return response
