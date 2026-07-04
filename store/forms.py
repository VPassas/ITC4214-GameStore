from django import forms
from .models import Game, Category


class GameForm(forms.ModelForm):
    """This form used in the custom store panel to add or edit a game. We leave out created_by because the view sets it to the logged in staff member. """
    class Meta:
        model = Game
        fields = ["title", "description", "price", "platform", "category", "image", "stock"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # games are placed in a leaf sub-category, so only offer categories that have a parent
        self.fields["category"].queryset = Category.objects.filter(parent__isnull=False)
        # give every field a Bootstrap class for styling depending on the type of widget
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs.setdefault("class", css)
