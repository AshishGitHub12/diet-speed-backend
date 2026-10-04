from rest_framework import serializers
from .models import SuccessStory, ExploreVideo, Recipe


class SuccessStorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SuccessStory
        fields = ['id', 'name', 'photo_url', 'weight_lost_kg', 'duration_text', 'testimonial', 'is_featured']


class ExploreVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExploreVideo
        fields = ['id', 'title', 'subtitle', 'thumbnail_url', 'video_url', 'duration_minutes', 'category', 'is_featured']


class RecipeListSerializer(serializers.ModelSerializer):
    """Lightweight — for Home strip and the Recipes grid list."""
    class Meta:
        model = Recipe
        fields = ['id', 'title', 'image_url', 'calories', 'prep_time_minutes', 'is_featured']


class RecipeDetailSerializer(serializers.ModelSerializer):
    """Full detail — for the recipe detail screen, includes ingredients/steps/macros."""
    class Meta:
        model = Recipe
        fields = [
            'id', 'title', 'image_url', 'calories', 'protein', 'carbs', 'fat', 'quantity_label',
            'prep_time_minutes', 'servings', 'suggested_meal_type', 'ingredients', 'steps', 'video_url',
        ]
