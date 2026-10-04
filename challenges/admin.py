from django.contrib import admin
from .models import Challenge, UserChallenge, ChallengeCheckIn

admin.site.register(Challenge)
admin.site.register(UserChallenge)
admin.site.register(ChallengeCheckIn)
