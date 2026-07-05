from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


class BootstrapFormMixin:
    """Adds Bootstrap classes to every field so built-in Django forms match the dark theme.
    Written once here and mixed into each form below so we don't repeat the styling loop."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    """A ModelForm built from the User model which lets a user view and edit their own first name, last name and email"""
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    """Django's built-in UserCreationForm, styled with Bootstrap classes."""


class StyledAuthenticationForm(BootstrapFormMixin, AuthenticationForm):
    """Django's built-in login form, styled with Bootstrap classes."""
