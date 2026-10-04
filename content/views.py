from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SuccessStory, ExploreVideo, Recipe
from .serializers import SuccessStorySerializer, ExploreVideoSerializer, RecipeListSerializer, RecipeDetailSerializer


class SuccessStoryListView(APIView):
    """GET /content/success-stories/?featured=true"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = SuccessStory.objects.all()
        if request.query_params.get('featured') == 'true':
            qs = qs.filter(is_featured=True)
        return Response(SuccessStorySerializer(qs, many=True).data)


class ExploreVideoListView(APIView):
    """GET /content/explore/?featured=true"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = ExploreVideo.objects.all()
        if request.query_params.get('featured') == 'true':
            qs = qs.filter(is_featured=True)
        return Response(ExploreVideoSerializer(qs, many=True).data)


class RecipeListView(APIView):
    """GET /content/recipes/?featured=true"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Recipe.objects.all()
        if request.query_params.get('featured') == 'true':
            qs = qs.filter(is_featured=True)
        return Response(RecipeListSerializer(qs, many=True).data)


class RecipeDetailView(APIView):
    """GET /content/recipes/<id>/"""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            recipe = Recipe.objects.get(pk=pk)
        except Recipe.DoesNotExist:
            return Response({'detail': 'Recipe not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(RecipeDetailSerializer(recipe).data)


class LogRecipeView(APIView):
    """
    POST /content/recipes/<id>/log/   body: { meal_type? }
    Logs this recipe straight into today's Diet Tracker as a real meal entry —
    reuses the existing `meals` app's MealEntry model so it shows up in the
    Diet Tracker and Meal Log exactly like any other logged food.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            recipe = Recipe.objects.get(pk=pk)
        except Recipe.DoesNotExist:
            return Response({'detail': 'Recipe not found.'}, status=status.HTTP_404_NOT_FOUND)

        from meals.models import MealEntry  # local import avoids a hard cross-app dependency at load time

        meal_type = request.data.get('meal_type') or recipe.suggested_meal_type
        valid_meal_types = [c[0] for c in Recipe.MEAL_TYPE_CHOICES]
        if meal_type not in valid_meal_types:
            return Response({'detail': f'meal_type must be one of {valid_meal_types}.'}, status=status.HTTP_400_BAD_REQUEST)

        entry = MealEntry.objects.create(
            user=request.user,
            meal_type=meal_type,
            name=recipe.title,
            calories=recipe.calories,
            protein=recipe.protein,
            carbs=recipe.carbs,
            fat=recipe.fat,
            quantity=recipe.quantity_label,
            date=timezone.localdate(),
        )
        return Response(
            {'detail': f'"{recipe.title}" added to {meal_type}.', 'meal_entry_id': entry.id},
            status=status.HTTP_201_CREATED,
        )
