from django.contrib import admin
from .models import Exercise, WorkoutTemplate, WorkoutExercise, WorkoutSession, SetLog


class WorkoutExerciseInline(admin.TabularInline):
    model = WorkoutExercise
    extra = 1


@admin.register(WorkoutTemplate)
class WorkoutTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'difficulty', 'duration_minutes', 'calories_burn', 'is_active']
    inlines = [WorkoutExerciseInline]


admin.site.register(Exercise)
admin.site.register(WorkoutSession)
admin.site.register(SetLog)
