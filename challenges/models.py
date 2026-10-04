from django.conf import settings
from django.db import models
from django.utils import timezone


class Challenge(models.Model):
    DIFFICULTY_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]

    title = models.CharField(max_length=120)
    description = models.TextField()
    icon = models.CharField(max_length=10, default='🏆')  # emoji, matches frontend
    duration_days = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='Easy')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.title

    @property
    def participants_count(self):
        return self.participants.count()


class UserChallenge(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='challenges')
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name='participants')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    joined_at = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField(default=timezone.localdate)
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_checkin_date = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'challenge']
        ordering = ['-joined_at']

    def __str__(self):
        return f"{self.user} - {self.challenge.title} ({self.status})"

    @property
    def end_date(self):
        from datetime import timedelta
        return self.start_date + timedelta(days=self.challenge.duration_days - 1)

    @property
    def days_elapsed(self):
        delta = (timezone.localdate() - self.start_date).days + 1
        return max(0, min(delta, self.challenge.duration_days))

    @property
    def progress_percent(self):
        if self.challenge.duration_days == 0:
            return 0
        return round((self.current_streak / self.challenge.duration_days) * 100)

    @property
    def checked_in_today(self):
        return self.last_checkin_date == timezone.localdate()


class ChallengeCheckIn(models.Model):
    user_challenge = models.ForeignKey(UserChallenge, on_delete=models.CASCADE, related_name='checkins')
    date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user_challenge', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.user_challenge} - {self.date}"
