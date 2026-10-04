from django.urls import path
from .views import SuccessStoryListView, ExploreVideoListView, RecipeListView, RecipeDetailView, LogRecipeView

urlpatterns = [
    path('success-stories/', SuccessStoryListView.as_view(), name='success-stories'),
    path('explore/', ExploreVideoListView.as_view(), name='explore-videos'),
    path('recipes/', RecipeListView.as_view(), name='recipes'),
    path('recipes/<int:pk>/', RecipeDetailView.as_view(), name='recipe-detail'),
    path('recipes/<int:pk>/log/', LogRecipeView.as_view(), name='recipe-log'),
]
