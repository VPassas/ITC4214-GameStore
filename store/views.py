"""
Customer views for the store.

Catalogue (home, game detail, category browsing, search),
ratings/likes AJAX endpoints, 
session cart, 
checkout and order flow (including Stripe payment). 

Staff only panel views are in staff_views.py
"""
import stripe
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.urls import reverse
from django.db.models import Avg
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Game, Category, Rating, Like, Order, OrderItem
from .forms import GameSearchForm, CheckoutForm
from . import cart as cart_helper
from . import recommend


def home(request):
    """the home page shows a hero banner plus a few curated rows (new arrivals, popular, top rated) instead of having the whole catalogue."""
    context = {
        "new_arrivals": Game.objects.order_by("-created_at")[:4],
        "popular_games": recommend.popular(4),
        # highest average rating first. Only games that have at least one rating
        "top_rated": (Game.objects.annotate(avg=Avg("ratings__score"))
                      .filter(avg__isnull=False).order_by("-avg")[:4]),
    }
    return render(request, "store/home.html", context)


def game_detail(request, id):
    """this shows the details of a single game and sends 404 if the id does not exist"""
    game = get_object_or_404(Game, id=id)

    # remember this game in the user's session so the dashboard can show "recently viewed"
    viewed = request.session.get("recently_viewed", [])  # list of game ids or empty list the first time
    if id in viewed:
        viewed.remove(id)            # if already seen take it out so we can move it to the front
    viewed.insert(0, id)             # newest viewed goes first
    request.session["recently_viewed"] = viewed[:6]  # keep only the 6 most recent

    summary = _rating_summary(game)
    # what has this user already done with this game
    user_score = 0
    user_liked = False
    if request.user.is_authenticated:
        rating = game.ratings.filter(user=request.user).first()
        user_score = rating.score if rating else 0
        user_liked = game.likes.filter(user=request.user).exists()

    context = {
        "game": game,
        "average": summary["average"],
        "rating_count": summary["count"],
        "user_score": user_score,
        "like_count": game.likes.count(),
        "user_liked": user_liked,
        "similar_games": recommend.similar_to(game),
    }
    return render(request, "store/game_detail.html", context)


def _rating_summary(game):
    """average score rounded and number of ratings for a game. Shared by game_detail and rate so we do not repeat the query"""
    avg = game.ratings.aggregate(avg=Avg("score"))["avg"]  # none if no ratings yet
    return {"average": round(avg, 1) if avg else 0, "count": game.ratings.count()}


@login_required
@require_POST
def rate(request, id):
    """an AJAX endpoint where we save or update the current user's 1-5 rating for a game and return the new average"""
    game = get_object_or_404(Game, id=id)
    try:
        score = int(request.POST.get("score", 0))
    except ValueError:
        score = 0
    if score < 1 or score > 5:
        return JsonResponse({"error": "Score must be 1-5"}, status=400)

    # update the user's existing rating or create one if this is their first
    Rating.objects.update_or_create(user=request.user, game=game, defaults={"score": score})

    summary = _rating_summary(game)
    return JsonResponse({"average": summary["average"], "count": summary["count"], "user_score": score})


@login_required
@require_POST
def toggle_like(request, id):
    """another AJAX endpoint where the user can like the game if not liked yet, otherwise unlike it and return the new like state and count"""
    game = get_object_or_404(Game, id=id)
    like, created = Like.objects.get_or_create(user=request.user, game=game)
    if not created:       # it already existed therefore this click means "unlike"
        like.delete()
    return JsonResponse({"liked": created, "count": game.likes.count()})


def category_games(request, id):
    """browsing a category sends the user to the search page with the category filter applied, therefore category and search share one page."""
    get_object_or_404(Category, id=id)   # 404 if the category does not exist
    return redirect(f"{reverse('store:search')}?category={id}")


def search(request):
    """search games using GameSearchForm (title/description text and category, platform and price filters).
    The same form and filter_queryset is used by the store admin panel as well"""
    form = GameSearchForm(request.GET or None)   # bound with whatever filters are in the URL
    games = Game.objects.all()
    if form.is_valid():
        games = form.filter_queryset(games)
    # the bound form keeps the user's chosen values, so no need to pass them back by hand
    return render(request, "store/search.html", {"form": form, "games": games})


def search_suggestions(request):
    """AJAX endpoint for the navbar live search. It returns up to 8 games that have a matching title withthe query as JSON so the dropdown can update as the user types"""
    q = request.GET.get("q", "").strip()
    results = []
    if len(q) >= 2:   # do not hit the DB for 1 character
        for game in Game.objects.filter(title__icontains=q)[:8]:
            results.append({
                "title": game.title,
                "price": str(game.price),
                "url": reverse("store:game_detail", args=[game.id]),
            })
    return JsonResponse({"results": results})


def cart_detail(request):
    """show the cart page. Every item with its quantity and subtotal as well as the grand total."""
    rows, total = cart_helper.items(request.session)
    return render(request, "store/cart.html", {"rows": rows, "total": total})


@require_POST
def cart_add(request, id):
    """add a single instance of a game to the cart and then go to the cart page."""
    game = get_object_or_404(Game, id=id)
    cart_helper.add(request.session, id)
    messages.success(request, f"Added {game.title} to your cart.")
    return redirect("store:cart_detail")


@require_POST
def cart_remove(request, id):
    """remove a game from the cart and then reload the cart page"""
    cart_helper.remove(request.session, id)
    messages.info(request, "Item removed from your cart.")
    return redirect("store:cart_detail")


@require_POST
def cart_update(request, id):
    """set the quantity of a game in the cart from the number input on the cart page."""
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    cart_helper.set_quantity(request.session, id, quantity)
    messages.success(request, "Cart updated.")
    return redirect("store:cart_detail")


@login_required   # only registered users can place an order (not guest accounts)
def checkout(request):
    """show the order summary and a details form. 
    On submit create the order and its items, empty the cart and go to the order confirmation page."""
    rows, total = cart_helper.items(request.session)
    if not rows:
        messages.warning(request, "Your cart is empty.")
        return redirect("store:cart_detail")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # make sure there is still enough stock for everything in the cart
            for row in rows:
                if row["quantity"] > row["game"].stock:
                    messages.warning(request, f"Sorry, only {row['game'].stock} of “{row['game'].title}” left in stock.")
                    return redirect("store:cart_detail")

            data = form.cleaned_data
            donation = data.get("donation") or 0
            order = Order.objects.create(
                user=request.user,
                full_name=data["full_name"], email=data["email"],
                address=data["address"], city=data["city"],
                postal_code=data["postal_code"], country=data["country"],
                donation=donation,
                total=total + donation,
                status="pending",   # becomes "paid" once payment succeeds
            )
            # snapshot each cart line into an order item
            for row in rows:
                OrderItem.objects.create(
                    order=order, game=row["game"], title=row["game"].title,
                    price=row["game"].price, quantity=row["quantity"],
                )
            # if Stripe is configured send the user to Stripe's checkout
            # otherwise the fall back is a simulated payment so the app still works
            if settings.STRIPE_SECRET_KEY:
                return redirect(_create_stripe_session(request, order))
            _complete_order(request, order)   # simulated payment which marks paid, reduces stock and clear cart
            messages.success(request, "Thank you! Your order has been placed (simulated payment).")
            return redirect("store:order_detail", id=order.id)
    else:
        # prefill from the logged in user's profile
        form = CheckoutForm(initial={
            "full_name": request.user.get_full_name(),
            "email": request.user.email,
        })
    return render(request, "store/checkout.html", {"form": form, "rows": rows, "total": total})


@login_required
def order_detail(request, id):
    """order confirmation and receipt. Users can only see their own orders"""
    order = get_object_or_404(Order, id=id, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})


def _complete_order(request, order):
    """finalise a paid order by marking it as paid, reduce each game's stock by the quantity bought and empty the cart. 
    This is used by the simulated checkout and the Stripe success handler"""
    order.status = "paid"
    order.save()
    for item in order.items.all():
        if item.game:   # the game might have been deleted since ordering
            item.game.stock = max(0, item.game.stock - item.quantity)
            item.game.save()
    cart_helper.clear(request.session)


def _create_stripe_session(request, order):
    """create a Stripe checkout session for an order and return its hosted payment URL"""
    stripe.api_key = settings.STRIPE_SECRET_KEY
    # one Stripe line item per order item (amounts are in cents)
    line_items = [{
        "price_data": {
            "currency": "eur",
            "product_data": {"name": item.title},
            "unit_amount": int(item.price * 100),
        },
        "quantity": item.quantity,
    } for item in order.items.all()]
    if order.donation:
        line_items.append({
            "price_data": {
                "currency": "eur",
                "product_data": {"name": "Donation"},
                "unit_amount": int(order.donation * 100),
            },
            "quantity": 1,
        })
    # where Stripe sends the user back after paying or cancelling (must be absolute URLs)
    success_url = request.build_absolute_uri(
        reverse("store:payment_success", args=[order.id])) + "?session_id={CHECKOUT_SESSION_ID}"
    cancel_url = request.build_absolute_uri(reverse("store:payment_cancel", args=[order.id]))
    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=line_items,
        customer_email=order.email,
        success_url=success_url,
        cancel_url=cancel_url,
    )
    return session.url


@login_required
def payment_success(request, id):
    """Stripe redirects here after a successful payment. we confirm it and mark the order paid"""
    order = get_object_or_404(Order, id=id, user=request.user)
    session_id = request.GET.get("session_id")
    if settings.STRIPE_SECRET_KEY and session_id:
        stripe.api_key = settings.STRIPE_SECRET_KEY
        session = stripe.checkout.Session.retrieve(session_id)
        # only finalise the order if Stripe actually confirms the payment
        if session.payment_status == "paid" and order.status != "paid":
            _complete_order(request, order)   # mark paid, reduce stock and clear cart
    messages.success(request, "Payment successful! Thank you for your order.")
    return redirect("store:order_detail", id=order.id)


@login_required
def payment_cancel(request, id):
    """Stripe redirects here if the user cancels. The order is marked as 'pending' and the cart is saved"""
    messages.warning(request, "Payment cancelled - your cart has been kept so you can try again.")
    return redirect("store:cart_detail")
