from django import forms
from django.db.models import Q
from .models import Game, Category


class BootstrapFormMixin:
    """this adds Bootstrap classes to every field so our forms match the theme.
    we write it once here and reuse it on every form (store and accounts)"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)


class GameForm(BootstrapFormMixin, forms.ModelForm):
    """this form used in the custom store panel to add or edit a game. We leave out created_by because the view sets it to the logged in staff member """
    class Meta:
        model = Game
        fields = ["title", "description", "price", "platform", "category", "image", "stock"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # games are placed in a sub-category so only offer categories that have a parent
        self.fields["category"].queryset = Category.objects.filter(parent__isnull=False)


class GameSearchForm(BootstrapFormMixin, forms.Form):
    """the search and filter form which is shared by the store admin panel and the customer search page.
    the filter_queryset method applies what the user filled in."""
    q = forms.CharField(required=False, label="", widget=forms.TextInput(attrs={"placeholder": "Search games..."}))
    category = forms.ModelChoiceField(required=False, queryset=Category.objects.all(), empty_label="All categories")
    platform = forms.ChoiceField(required=False, choices=[("", "All platforms")] + Game.PLATFORM_CHOICES)
    min_price = forms.DecimalField(required=False, min_value=0, widget=forms.NumberInput(attrs={"placeholder": "Min $"}))
    max_price = forms.DecimalField(required=False, min_value=0, widget=forms.NumberInput(attrs={"placeholder": "Max $"}))

    def filter_queryset(self, games):
        """apply the filters to a Game queryset, only where the user gave a value."""
        data = self.cleaned_data
        if data.get("q"):
            games = games.filter(Q(title__icontains=data["q"]) | Q(description__icontains=data["q"]))
        if data.get("category"):
            category = data["category"]
            # a top level category should include the games of its sub-categories'
            games = games.filter(Q(category=category) | Q(category__parent=category))
        if data.get("platform"):
            games = games.filter(platform=data["platform"])
        if data.get("min_price") is not None:
            games = games.filter(price__gte=data["min_price"])
        if data.get("max_price") is not None:
            games = games.filter(price__lte=data["max_price"])
        return games


class CheckoutForm(BootstrapFormMixin, forms.Form):
    """Contact and shipping details for checkout as well as an optional donation"""
    full_name = forms.CharField(max_length=200, label="Full name")
    email = forms.EmailField()
    address = forms.CharField(max_length=255)
    city = forms.CharField(max_length=100)
    postal_code = forms.CharField(max_length=20, label="Postal code")
    country = forms.CharField(max_length=100)
    donation = forms.DecimalField(
        required=False, min_value=0, initial=0, decimal_places=2,
        label="Add a donation (optional)",
        widget=forms.NumberInput(attrs={"placeholder": "0.00"}),
    )
