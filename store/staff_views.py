"""views for the in store admin panel which is used by the owner and employees
it is separate from views.py which has the customer facing pages"""
from functools import wraps
from urllib.parse import urlencode
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from .models import Game
from .forms import GameForm, GameSearchForm
from . import roles


# wraps a panel view and blocks anyone who is not staff before the view runs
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
    """list every game with search and filter from GameSearchForm. Each row knows whether this user may edit it or not"""
    form = GameSearchForm(request.GET or None)   # only when the user submits a search
    games = Game.objects.all()
    if form.is_valid():
        games = form.filter_queryset(games)      # reuse the form's filtering

    # map each column to a real db field. if we do not do this a user can use any field in the database to sort
    sort_map = {
        "title": "title",
        "category": "category__name",
        "price": "price",
        "stock": "stock",
        "created_by": "created_by__username",
    }
    current_sort = request.GET.get("sort", "title")
    if current_sort not in sort_map:
        current_sort = "title"
    current_dir = request.GET.get("dir", "asc")
    order_field = sort_map[current_sort]
    if current_dir == "desc":
        order_field = "-" + order_field
    games = games.order_by(order_field)

    games = list(games)
    for game in games:
        # tag each row so the template knows whether this user may edit/delete it
        game.editable = roles.can_edit_game(request.user, game)

    # keep any active search filters when building the sort links
    filter_params = {}
    for key in ("q", "category", "platform", "min_price", "max_price"):
        value = request.GET.get(key)
        if value:
            filter_params[key] = value

    context = {
        "games": games,
        "form": form,
        "columns": [("title", "Title"), ("category", "Category"), ("price", "Price"),
                    ("stock", "Stock"), ("created_by", "Created by")],
        "current_sort": current_sort,
        "current_dir": current_dir,
        "filter_qs": urlencode(filter_params),
    }
    return render(request, "store/panel/panel_list.html", context)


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
