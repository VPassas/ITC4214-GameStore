from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from store.models import Game
from store.recommend import recommend_for
from .forms import ProfileForm, RegisterForm


def register(request):
    """register a new user with our RegisterForm (Django's UserCreationForm styled with Bootstrap). It creates the user (password hashed), logs them in and sends them home. On GET it shows the empty form."""
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()       # creates the user and hashes the password
            login(request, user)     # log the new user in
            return redirect("store:home")
    else:
        form = RegisterForm() # show the empty form
    return render(request, "accounts/register.html", {"form": form})


@login_required   # only logged in users can reach this page
def dashboard(request):
    """the user's personal dashboard which has the account summary and the games recently viewed."""
    viewed_ids = request.session.get("recently_viewed", [])
    # get the games in one query and then reorder them to be newest first
    games_by_id = {game.id: game for game in Game.objects.filter(id__in=viewed_ids)}
    recently_viewed = [games_by_id[i] for i in viewed_ids if i in games_by_id]
    context = {
        "recently_viewed": recently_viewed,
        "recommended": recommend_for(request.user),
        "orders": request.user.orders.all()[:5],   # the user's most recent orders
    }
    return render(request, "accounts/dashboard.html", context)


@login_required   # only logged in users can reach this page
def profile(request):
    """show the logged in user's profile and let them update it. Instance=request.user ties the form to this user"""
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user) # prepopulate the form with the user's current info
    return render(request, "accounts/profile.html", {"form": form})
