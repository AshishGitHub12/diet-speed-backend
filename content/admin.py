from django.contrib import admin
from .models import SuccessStory, ExploreVideo, Recipe


@admin.register(SuccessStory)
class SuccessStoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'weight_lost_kg', 'duration_text', 'is_featured', 'order']
    list_editable = ['is_featured', 'order']


@admin.register(ExploreVideo)
class ExploreVideoAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'duration_minutes', 'is_featured', 'order']
    list_editable = ['is_featured', 'order']


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['title', 'calories', 'prep_time_minutes', 'suggested_meal_type', 'is_featured', 'order']
    list_editable = ['is_featured', 'order']
