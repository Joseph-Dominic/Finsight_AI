from django.contrib import admin
from .models import SavingsScheme


@admin.register(SavingsScheme)
class SavingsSchemeAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'official_website_url', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'short_description', 'eligibility')