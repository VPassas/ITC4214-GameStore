from django.urls import path
from . import views
from . import staff_views

# refer to these urls as "store:home" to avoid name collisions with other apps
app_name = "store"

urlpatterns = [
    # catalogue and search
    path("", views.home, name="home"),
    path("search/", views.search, name="search"),
    path("search/suggest/", views.search_suggestions, name="search_suggest"),  # live search JSON
    path("game/<int:id>/", views.game_detail, name="game_detail"),
    # ratings and likes (AJAX endpoints, return JSON)
    path("game/<int:id>/rate/", views.rate, name="rate"),
    path("game/<int:id>/like/", views.toggle_like, name="toggle_like"),
    # category/sub-category browsing
    path("category/<int:id>/", views.category_games, name="category_games"),
    # shopping cart
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:id>/", views.cart_remove, name="cart_remove"),
    path("cart/update/<int:id>/", views.cart_update, name="cart_update"),
    # checkout and orders (includingStripe success/cancel returns)
    path("cart/checkout/", views.checkout, name="checkout"),
    path("order/<int:id>/", views.order_detail, name="order_detail"),
    path("order/<int:id>/success/", views.payment_success, name="payment_success"),
    path("order/<int:id>/cancel/", views.payment_cancel, name="payment_cancel"),

    #  store admin panel (owner and employees)
    path("manage/", staff_views.game_list, name="panel_list"),
    path("manage/new/", staff_views.game_create, name="panel_create"),
    path("manage/<int:id>/edit/", staff_views.game_edit, name="panel_edit"),
    path("manage/<int:id>/delete/", staff_views.game_delete, name="panel_delete"),
]
