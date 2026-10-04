from django.conf import settings
from django.db import models
from django.utils import timezone


class Exercise(models.Model):
    """Reusable exercise library entry — shared across workout templates."""
    name = models.CharField(max_length=120, unique=True)
    muscle_group = models.CharField(max_length=40)  # 'Chest', 'Back', 'Legs', 'Shoulders', 'Core', ...
    icon = models.CharField(max_length=40, default='fitness-outline')  # Ionicons glyph name
    default_instructions = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['muscle_group', 'name']

    def __str__(self):
        return self.name


class WorkoutTemplate(models.Model):
    """A pickable workout from the library (e.g. 'Full Body Strength')."""
    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    name = models.CharField(max_length=120)
    type = models.CharField(max_length=60)  # 'Strength Training', 'Cardio', 'HIIT', 'Single Exercise', ...
    duration_minutes = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='beginner')
    calories_burn = models.PositiveIntegerField(help_text='Estimated calories for a full completion.')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Custom (user-built) templates: null created_by = a built-in/admin template visible to everyone.
    # A non-null created_by is a user's own plan — including a 1-exercise "just train this" plan —
    # and is only shown to that user, never to others.
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='custom_workouts'
    )
    is_custom = models.BooleanField(default=False)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def total_sets(self):
        return sum(we.target_sets for we in self.workout_exercises.all())

    def muscle_groups_breakdown(self):
        """Groups this template's exercises by muscle group, in a stable order."""
        groups = {}
        for we in self.workout_exercises.select_related('exercise').order_by('order'):
            key = we.exercise.muscle_group
            groups.setdefault(key, []).append(we)
        return groups


class WorkoutExercise(models.Model):
    """One prescribed exercise inside a template, with its target sets/reps/weight."""
    template = models.ForeignKey(WorkoutTemplate, on_delete=models.CASCADE, related_name='workout_exercises')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='used_in')
    order = models.PositiveIntegerField(default=0)
    target_sets = models.PositiveIntegerField(default=3)
    target_reps = models.PositiveIntegerField(default=12)
    target_weight_kg = models.FloatField(default=0)  # 0 == bodyweight
    rest_seconds = models.PositiveIntegerField(default=60)
    instructions = models.TextField(blank=True, default='')  # overrides exercise.default_instructions if set

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.template.name} - {self.exercise.name}"

    @property
    def effective_instructions(self):
        return self.instructions or self.exercise.default_instructions


class WorkoutSession(models.Model):
    """One instance of a user doing a template, on a given date."""
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='workout_sessions')
    template = models.ForeignKey(WorkoutTemplate, on_delete=models.CASCADE, related_name='sessions')
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='in_progress')
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    calories_burned = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-date', '-started_at']

    def __str__(self):
        return f"{self.user} - {self.template.name} ({self.date})"

    @property
    def completed_sets_count(self):
        return self.set_logs.count()

    @property
    def total_sets_target(self):
        return self.template.total_sets

    @property
    def total_volume_kg(self):
        return sum(sl.reps * sl.weight_kg for sl in self.set_logs.all())


class SetLog(models.Model):
    """An actually-logged set within a session — the user's real reps/weight, not the target."""
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name='set_logs')
    workout_exercise = models.ForeignKey(WorkoutExercise, on_delete=models.CASCADE, related_name='set_logs')
    set_number = models.PositiveIntegerField()  # 1-indexed within this exercise
    reps = models.PositiveIntegerField()
    weight_kg = models.FloatField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['session', 'workout_exercise', 'set_number']
        ordering = ['workout_exercise__order', 'set_number']

    def __str__(self):
        return f"{self.session} - {self.workout_exercise.exercise.name} set {self.set_number}"
