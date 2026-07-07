from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from store.forms import BootstrapFormMixin   # this is imported from store/forms.py so we will not re write it


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    """a ModelForm built from the User model which lets a user view and edit their first name, last name and email"""
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    """django's built in UserCreationForm styled with Bootstrap classes"""


class StyledAuthenticationForm(BootstrapFormMixin, AuthenticationForm):
    """django's built in login form styled with Bootstrap classes"""
