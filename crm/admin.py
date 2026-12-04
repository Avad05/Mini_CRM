from django.contrib import admin

from .models import Deal, Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "status", "owner", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "company", "email")


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ("title", "value", "stage", "owner", "created_at")
    list_filter = ("stage",)
    search_fields = ("title",)
