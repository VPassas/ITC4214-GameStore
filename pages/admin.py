"""Admin registration for the pages app (the owner reads contact messages in the Django admin panel)."""
from django.contrib import admin
from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    # list of messages visitors sent with a 'handled' flag the owner can tick
    list_display = ("subject", "name", "email", "handled", "created_at")
    list_filter = ("handled", "created_at")
    search_fields = ("name", "email", "subject")
