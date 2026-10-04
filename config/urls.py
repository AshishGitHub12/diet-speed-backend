from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path("api/", include("profiles.urls")),
    path('api/weight/', include('weights.urls')),
    path('api/meals/', include('meals.urls')),
    path('api/challenges/', include('challenges.urls')),
    path('api/workouts/', include('workouts.urls')),
    path('api/content/', include('content.urls')),
]
