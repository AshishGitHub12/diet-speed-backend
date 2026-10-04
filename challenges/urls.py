from django.urls import path
from .views import ChallengeListView, MyChallengesView, JoinChallengeView, LeaveChallengeView, CheckInView

urlpatterns = [
    path('', ChallengeListView.as_view(), name='challenges-list'),
    path('my/', MyChallengesView.as_view(), name='challenges-mine'),
    path('<int:pk>/join/', JoinChallengeView.as_view(), name='challenges-join'),
    path('<int:pk>/leave/', LeaveChallengeView.as_view(), name='challenges-leave'),
    path('<int:pk>/checkin/', CheckInView.as_view(), name='challenges-checkin'),
]
