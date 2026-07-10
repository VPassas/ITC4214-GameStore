"""Admin site registrations for the store models (the owner uses these at /admin/)."""
from django.contrib import admin
from .models import Category, Game, Rating, Like, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    # categories and sub-categories. 'parent' shows which top-level a sub-category belongs to
    list_display = ("name", "parent")
    list_filter = ("parent",)


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    # columns shown in the games list
    list_display = ("title", "category", "platform", "price", "stock")
    # sidebar filters
    list_filter = ("category", "platform")
    # search box for title
    search_fields = ("title",)

# here we register the Rating and Like models with the admin site so we can see them in the admin panel. We also customize the list display and filters for each model.
@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("user", "game", "score", "created_at")
    list_filter = ("score",)

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    # who liked which game and when
    list_display = ("user", "game", "created_at")


class OrderItemInline(admin.TabularInline):
    # show an order's line items inside the order's own page
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # browse/search customer orders. Each order lists its items inline (above)
    list_display = ("id", "user", "full_name", "total", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("full_name", "email", "user__username")
    inlines = [OrderItemInline]
