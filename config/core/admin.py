from django.contrib import admin
from .models import AdBanner, UserProcessedImage

@admin.register(AdBanner)
class AdBannerAdmin(admin.ModelAdmin):
    # What columns to show in the admin list view
    list_display = ('title', 'location', 'is_active', 'created_at')
    
    # Add filters on the right sidebar
    list_filter = ('location', 'is_active')
    
    # Add a search bar for titles
    search_fields = ('title',)
    
    # Make 'is_active' editable directly from the list view
    list_editable = ('is_active',)

@admin.register(UserProcessedImage)
class UserProcessedImageAdmin(admin.ModelAdmin):
    list_display = ('user', 'original_filename', 'processed_at')
    list_filter = ('processed_at',)
    search_fields = ('user__username', 'original_filename')