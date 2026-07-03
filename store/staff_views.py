"""views for the in store admin panel which is used by the owner and employees
it is separate from views.py which holds the customer facing pages"""
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from .models import Game
from .forms import GameForm
from . import roles


def staff_required(view):
    """guests are sent to log in, customers get 403, staff pass"""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not roles.is_staff_member(request.user):
            raise PermissionDenied   # logged in but not a poweruser
        return view(request, *args, **kwargs)
    return wrapper


@staff_required
def game_list(request):
    """list every game, each row knows whether this user may edit it or not"""
    games = list(Game.objects.all().order_by("title"))
    for game in games:
        game.editable = roles.can_edit_game(request.user, game)
    return render(request, "store/panel/panel_list.html", {"games": games})


@staff_required
def game_create(request):
    """add a new game and stamp the current staff member as its creator"""
    if request.method == "POST":
        form = GameForm(request.POST, request.FILES)
        if form.is_valid():
            game = form.save(commit=False)   # build the object but do not save yet
            game.created_by = request.user    # record who owns it
            game.save()
            messages.success(request, f"Created “{game.title}”.")
            return redirect("store:panel_list")
    else:
        form = GameForm()
    return render(request, "store/panel/game_form.html", {"form": form, "heading": "Add game"})


@staff_required
def game_edit(request, id):
    """edit a game only if this user is allowed to (owner or the employee who made it)"""
    game = get_object_or_404(Game, id=id)
    if not roles.can_edit_game(request.user, game):
        raise PermissionDenied
    if request.method == "POST":
        form = GameForm(request.POST, request.FILES, instance=game)
        if form.is_valid():
            form.save()
            messages.success(request, f"Updated “{game.title}”.")
            return redirect("store:panel_list")
    else:
        form = GameForm(instance=game)
    return render(request, "store/panel/game_form.html", {"form": form, "heading": f"Edit {game.title}"})


@staff_required
def game_delete(request, id):
    """delete a game after a confirmation page. This has the same permission rule as editing does."""
    game = get_object_or_404(Game, id=id)
    if not roles.can_edit_game(request.user, game):
        raise PermissionDenied
    if request.method == "POST":
        title = game.title
        game.delete()
        messages.success(request, f"Deleted “{title}”.")
        return redirect("store:panel_list")
    return render(request, "store/panel/game_confirm_delete.html", {"game": game})
