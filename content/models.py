from django.db import models


class SuccessStory(models.Model):
    """Admin-curated transformation story — shown on Home (featured) and the full list screen."""
    name = models.CharField(max_length=80)
    photo_url = models.URLField(blank=True, default='')
    weight_lost_kg = models.FloatField(null=True, blank=True)
    duration_text = models.CharField(max_length=40, blank=True, default='')  # e.g. "in 3 months"
    testimonial = models.TextField(blank=True, default='')
    is_featured = models.BooleanField(default=True)  # featured = shown on Home strip
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name_plural = 'Success stories'

    def __str__(self):
        return self.name


class ExploreVideo(models.Model):
    """Admin-curated workout/tips video — embedded via YouTube/Vimeo URL."""
    title = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=120, blank=True, default='')  # e.g. "Workout Video"
    thumbnail_url = models.URLField(blank=True, default='')
    video_url = models.URLField(help_text='A YouTube or Vimeo video URL.')
    duration_minutes = models.PositiveIntegerField(default=0)
    category = models.CharField(max_length=40, blank=True, default='')
    is_featured = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title


class Recipe(models.Model):
    """Admin-curated recipe — can be logged straight into the user's Diet Tracker."""
    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('snack', 'Snack'),
        ('dinner', 'Dinner'),
    ]

    title = models.CharField(max_length=120)
    image_url = models.URLField(blank=True, default='')
    calories = models.PositiveIntegerField(default=0)
    protein = models.FloatField(default=0)
    carbs = models.FloatField(default=0)
    fat = models.FloatField(default=0)
    quantity_label = models.CharField(max_length=40, default='1 serving')  # copied onto the logged meal entry
    prep_time_minutes = models.PositiveIntegerField(default=0)
    servings = models.PositiveIntegerField(default=1)
    suggested_meal_type = models.CharField(max_length=10, choices=MEAL_TYPE_CHOICES, default='breakfast')
    ingredients = models.JSONField(default=list)  # ["2 eggs", "1 cup spinach", ...]
    steps = models.JSONField(default=list)        # ["Heat the pan...", "Add eggs...", ...]
    video_url = models.URLField(blank=True, default='')
    is_featured = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title
