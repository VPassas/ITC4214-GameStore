from .models import Category
from . import cart as cart_helper


def categories(request):
    """base.html needs to know about all categories, since the navbar is shared we cannot have view for it, instead, this contest processor was created to pass the categories to all templates"""
    return {"categories": Category.objects.all()}


def cart(request):
    """makes the cart item count available to every template through the navbar"""
    return {"cart_count": cart_helper.count(request.session)}
