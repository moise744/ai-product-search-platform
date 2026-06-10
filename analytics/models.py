from django.db import models
from catalog.models import Product

class UserProfile(models.Model):
    user_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

class UserBehavior(models.Model):
    ACTION_CHOICES = (
        ('search', 'Search'),
        ('click', 'Click'),
        ('purchase', 'Purchase'),
        ('view', 'View'),
        ('recommendation_click', 'Recommendation Click'),
    )
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)
    action_type = models.CharField(max_length=50, choices=ACTION_CHOICES)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    context = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

class SearchHistory(models.Model):
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)
    query = models.CharField(max_length=512)
    results_count = models.IntegerField(default=0)
    latency_ms = models.IntegerField(default=0)
    is_hybrid = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
