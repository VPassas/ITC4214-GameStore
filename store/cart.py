"""The cart is kept in the session as a dictionary that maps game id (string) with quantity, for example {"5": 2, "8": 1}. Keeping this here means the views and the context processor don't have to repeat it. """


from decimal import Decimal
from .models import Game

CART_SESSION_KEY = "cart"


def _get_cart(session):
    """return the cart dict from the session. The first time, an empty one is created."""
    return session.setdefault(CART_SESSION_KEY, {})


def add(session, game_id, quantity=1):
    """add the `quantity` of a game to the cart (increases it if already there)."""
    cart = _get_cart(session)
    key = str(game_id)
    cart[key] = cart.get(key, 0) + quantity
    session.modified = True   # tell Django the session changed so it gets saved


def remove(session, game_id):
    """remove a game from the cart"""
    cart = _get_cart(session)
    cart.pop(str(game_id), None)   # None default = no error if it isn't there
    session.modified = True


def set_quantity(session, game_id, quantity):
    """set the exact quantity for a game. if it drops to 0 or below remove it from the cart"""
    cart = _get_cart(session)
    key = str(game_id)
    if quantity > 0:
        cart[key] = quantity
    else:
        cart.pop(key, None)
    session.modified = True


def clear(session):
    """empty the whole cart (used after checkout)"""
    session[CART_SESSION_KEY] = {}
    session.modified = True


def items(session):
    """turn the {id: qty} dict into display rows plus the grand total. This returns (rows, total) and each row is {game, quantity, subtotal}"""
    cart = _get_cart(session)
    rows = []
    total = Decimal("0.00")
    for game in Game.objects.filter(id__in=cart.keys()):
        quantity = cart[str(game.id)]
        subtotal = game.price * quantity
        total += subtotal
        rows.append({"game": game, "quantity": quantity, "subtotal": subtotal})
    return rows, total


def count(session):
    """total number of items (sum of quantities) for the navbar"""
    return sum(_get_cart(session).values())
