from django.urls import path
from .views import ProcessImageView, AdBannerView

urlpatterns = [
    # Endpoint for the AI background removal and vectorization
    # Frontend will call: POST /api/process-image/
    path('process-image/', ProcessImageView.as_view(), name='process-image'),
    
    # Endpoint to fetch active Adsterra banners
    # Frontend will call: GET /api/ads/
    path('ads/', AdBannerView.as_view(), name='ads'),
]