"""
the models are connected by foreign keys:
Category: a game category which is self-referencing (parent) so one table holds both top-level categories and their sub-categories.
  
Game: one catalogue item which can belong to a category/sub-category and to the account that created it

Rating: user's 1-5 star rating of a game (one per user per game).

Like: a user 'liking' a game (one per user per game).

Order: one checkout by a user (contact details, totals, status).

OrderItem: one line of an order (a game + quantity + a price snapshot).


relationships:
Category -> Category: One to many self-referencing relationship. A parent category can have many subcategories, while each subcategory has zero or one parent.
Category -> Game: One to many. A category can contain many games, while each game belongs to one category.
User -> Game: One to many. A user can create many games, while each game is created by zero or one user.
Game -> Rating: One to many. A game can have many ratings, while each rating belongs to one game.
User -> Rating: One to many. A user can rate many games, but can only submit one rating per game.
Game -> Like: One to many. A game can have many likes, while each like belongs to one game.
User -> Like: One to many. A user can like many games, but can only like each game once.
User -> Order: One to many. A user can place many orders, while each order belongs to one user.
Order -> OrderItem: One to many. An order can contain many order items, while each order item belongs to one order.
Game -> OrderItem: One to many. A game can appear in many order items, while each order item refers to zero or one game if the original game has been deleted.

Rating and Like models also create many to many relationships between users and games, 
as Rating stores the score and Like records that the relationship exists.
"""


from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    """A game category, e.g. Action, RPG, Sports.
    A category can be top level (if the parent is empty) or a sub-category that points to its parent. This allows one table to keep both levels."""
    
    name = models.CharField(max_length=100)
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="subcategories"
    )

    class Meta:
        # without this the admin would see "Categorys", due to how Django makes words plural by itself
        verbose_name_plural = "Categories"

    def __str__(self):
        # show "Parent > Child" for sub-categories so dropdowns/admin are clear
        if self.parent:
            return f"{self.parent.name} › {self.name}"
        return self.name


class Game(models.Model):
    """A game sold in the store (one catalogue item)."""

    # dropdown menu for platform options in the admin panel
    PLATFORM_CHOICES = [
        ("PC", "PC"),
        ("PS5", "PlayStation 5"),
        ("Xbox", "Xbox Series X|S"),
        ("Switch", "Nintendo Switch"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="PC")
    # each game belongs to a category and if the category is deleted its games go too
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="games"
    )
    image = models.ImageField(upload_to="games/", blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    # the employee/owner who manages this game. SET_NULL is used so deleting a user does not delete their games
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="games_created"
    )

    def __str__(self):
        return self.title


class Rating(models.Model):
    """a user's star rating out of 5 for one game."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ratings")
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="ratings")
    score = models.PositiveSmallIntegerField()  # we only ever store 1 to 5
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # a user can only have one rating per game and rating again updates the old one
        unique_together = ("user", "game")

    def __str__(self):
        return f"{self.user.username} rated {self.game.title}: {self.score}"


class Like(models.Model):
    """ a user 'liking' a game. The row existing means they like it if there is no row means they do not"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # a user can only like a game once
        unique_together = ("user", "game")

    def __str__(self):
        return f"{self.user.username} likes {self.game.title}"


class Order(models.Model):
    """one checkout made by a user. It holds their details, the totals and the status"""
    STATUS_CHOICES = [("pending", "Pending"), ("paid", "Paid")]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    donation = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=8, decimal_places=2, default=0)  # items + donation
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest orders first

    def __str__(self):
        return f"Order #{self.id} by {self.user.username} (${self.total})"


class OrderItem(models.Model):
    """one line in an order. We snapshot the title and price so old orders remain correct
    even if the game is renamed, repriced or deleted"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    game = models.ForeignKey(Game, on_delete=models.SET_NULL, null=True, related_name="order_items")
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=6, decimal_places=2)  # unit price at time of purchase
    quantity = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.title}"
