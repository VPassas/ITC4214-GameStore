"""this file injects shared data (categories, cart count, user role flags)
into every template so the navbar always has what it needs without each view passing it."""
from .models import Category
from . import cart as cart_helper
from . import roles


def categories(request):
    """base.html needs to know about all categories, since the navbar is shared we cannot have view for it, instead, this contest processor was created to pass the categories to all templates. We return only the top-level ones and prefetch their sub-categories so the navbar dropdown can nest them in one query."""
    top_level = Category.objects.filter(parent__isnull=True).prefetch_related("subcategories")
    return {"categories": top_level}


def cart(request):
    """makes the cart item count available to every template through the navbar"""
    return {"cart_count": cart_helper.count(request.session)}


def user_roles(request):
    """make visible the current user's role flags to every template so the navbar can show the right links"""
    return {
        "is_owner": roles.is_owner(request.user),
        "is_employee": roles.is_employee(request.user),
        "is_staff_member": roles.is_staff_member(request.user),
    }
