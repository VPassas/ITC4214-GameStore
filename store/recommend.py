"""
  - recommend_for(user): personalized, based on the categories a user likes or rates highly
  - similar_to(game): content based, other games in the same category
Both functions fall back so a page always has something to show
"""
from django.db.models import Count
from .models import Game, Like, Rating


def popular(limit=3):
    """most liked games overall which is used for new users and as a fallback"""
    return Game.objects.annotate(num_likes=Count("likes")).order_by("-num_likes")[:limit]


def recommend_for(user, limit=3):
    """the personalized picks are games from the categories this user has shown interest in (liked, or rated 4+), excluding ones they already interacted with. It falls back to the most popular games when the user has no history yet"""
    liked_ids = Like.objects.filter(user=user).values_list("game_id", flat=True)
    loved_ids = Rating.objects.filter(user=user, score__gte=4).values_list("game_id", flat=True)
    interested_ids = set(liked_ids) | set(loved_ids)

    if interested_ids:
        # which categories do those games belong to?
        category_ids = (Game.objects.filter(id__in=interested_ids)
                        .values_list("category_id", flat=True).distinct())
        recs = (Game.objects.filter(category_id__in=category_ids)
                .exclude(id__in=interested_ids)
                .order_by("?")[:limit])          # a bit of variety each visit
        if recs:
            return recs

    return popular(limit)


def similar_to(game, limit=3):
    """Content based similarity meaning other games in the same category as this one"""
    return (Game.objects.filter(category=game.category)
            .exclude(id=game.id)
            .order_by("?")[:limit])
