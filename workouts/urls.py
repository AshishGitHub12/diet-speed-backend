from django.urls import path
from .views import (
    WorkoutTemplateListView, WorkoutTemplateDetailView, WeekStripView, TodaySessionView,
    StartSessionView, LogSetView, FinishSessionView, AbandonSessionView,
    ExerciseLibraryView, CreateWorkoutTemplateView, DeleteWorkoutTemplateView,
)

urlpatterns = [
    path('templates/', WorkoutTemplateListView.as_view(), name='workout-templates'),
    path('templates/create/', CreateWorkoutTemplateView.as_view(), name='workout-template-create'),
    path('templates/<int:pk>/', WorkoutTemplateDetailView.as_view(), name='workout-template-detail'),
    path('templates/<int:pk>/delete/', DeleteWorkoutTemplateView.as_view(), name='workout-template-delete'),
    path('exercises/', ExerciseLibraryView.as_view(), name='workout-exercises'),
    path('week/', WeekStripView.as_view(), name='workout-week'),
    path('today/', TodaySessionView.as_view(), name='workout-today'),
    path('sessions/start/', StartSessionView.as_view(), name='workout-session-start'),
    path('sessions/<int:pk>/log-set/', LogSetView.as_view(), name='workout-session-log-set'),
    path('sessions/<int:pk>/finish/', FinishSessionView.as_view(), name='workout-session-finish'),
    path('sessions/<int:pk>/abandon/', AbandonSessionView.as_view(), name='workout-session-abandon'),
]
