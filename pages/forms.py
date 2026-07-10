from django import forms
from store.forms import BootstrapFormMixin   # shared Bootstrap which is defined once in the store app
from .models import ContactMessage


class ContactForm(BootstrapFormMixin, forms.ModelForm):
    """the contact page form. A ModelForm on ContactMessage so a valid submit saves a message"""
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5}),
        }
