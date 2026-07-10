"""URLs for the accounts app: register, login, logout, profile and dashboard"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import StyledAuthenticationForm

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    # Django built in login and logout view on which we give our templates
    path("login/", auth_views.LoginView.as_view(
        template_name="accounts/login.html",
        authentication_form=StyledAuthenticationForm,   # use our Bootstrap-styled login form
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
