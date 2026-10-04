from rest_framework import serializers
from .models import Exercise, WorkoutTemplate, WorkoutExercise, WorkoutSession, SetLog


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ['id', 'name', 'muscle_group', 'icon', 'default_instructions']


class WorkoutExerciseSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='exercise.name', read_only=True)
    muscle_group = serializers.CharField(source='exercise.muscle_group', read_only=True)
    icon = serializers.CharField(source='exercise.icon', read_only=True)
    instructions = serializers.CharField(source='effective_instructions', read_only=True)
    # Filled in only inside a session context (see WorkoutSessionSerializer) — null in the plain template view.
    logged_sets = serializers.SerializerMethodField()

    class Meta:
        model = WorkoutExercise
        fields = [
            'id', 'name', 'muscle_group', 'icon', 'instructions', 'order',
            'target_sets', 'target_reps', 'target_weight_kg', 'rest_seconds',
            'logged_sets',
        ]

    def get_logged_sets(self, obj):
        session = self.context.get('session')
        if session is None:
            return None
        logs = [sl for sl in self.context.get('set_logs', []) if sl.workout_exercise_id == obj.id]
        return SetLogSerializer(sorted(logs, key=lambda s: s.set_number), many=True).data


class WorkoutTemplateSerializer(serializers.ModelSerializer):
    total_sets = serializers.IntegerField(read_only=True)
    muscle_groups = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()

    class Meta:
        model = WorkoutTemplate
        fields = [
            'id', 'name', 'type', 'duration_minutes', 'difficulty',
            'calories_burn', 'total_sets', 'muscle_groups', 'is_custom', 'is_owner',
        ]

    def get_is_owner(self, obj):
        request = self.context.get('request')
        return bool(request and request.user.is_authenticated and obj.created_by_id == request.user.id)

    def get_muscle_groups(self, obj):
        groups = obj.muscle_groups_breakdown()
        return [
            {
                'id': label.lower().replace(' ', '_'),
                'label': label,
                'exercises': WorkoutExerciseSerializer(exercises, many=True, context=self.context).data,
            }
            for label, exercises in groups.items()
        ]


class SetLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SetLog
        fields = ['id', 'workout_exercise', 'set_number', 'reps', 'weight_kg', 'completed_at']
        read_only_fields = ['id', 'completed_at']


class WorkoutSessionSerializer(serializers.ModelSerializer):
    template = serializers.SerializerMethodField()
    completed_sets_count = serializers.IntegerField(read_only=True)
    total_sets_target = serializers.IntegerField(read_only=True)
    total_volume_kg = serializers.FloatField(read_only=True)

    class Meta:
        model = WorkoutSession
        fields = [
            'id', 'template', 'date', 'status', 'started_at', 'finished_at',
            'duration_seconds', 'calories_burned',
            'completed_sets_count', 'total_sets_target', 'total_volume_kg',
        ]

    def get_template(self, obj):
        set_logs = list(obj.set_logs.all())
        context = {'session': obj, 'set_logs': set_logs}
        return WorkoutTemplateSerializer(obj.template, context=context).data


class CustomExerciseEntrySerializer(serializers.Serializer):
    """
    One exercise entry when a user builds their own workout.
    Either `exercise_id` (pick from the library) or `name` + `muscle_group`
    (define a brand-new exercise on the fly) must be provided.
    A plan can contain just one of these — that's the "single exercise" case.
    """
    exercise_id = serializers.IntegerField(required=False)
    name = serializers.CharField(required=False, max_length=120)
    muscle_group = serializers.CharField(required=False, max_length=40)
    icon = serializers.CharField(required=False, max_length=40, default='fitness-outline')
    instructions = serializers.CharField(required=False, allow_blank=True, default='')
    target_sets = serializers.IntegerField(min_value=1, default=3)
    target_reps = serializers.IntegerField(min_value=1, default=12)
    target_weight_kg = serializers.FloatField(min_value=0, default=0)
    rest_seconds = serializers.IntegerField(min_value=0, default=60)

    def validate(self, data):
        if not data.get('exercise_id') and not (data.get('name') and data.get('muscle_group')):
            raise serializers.ValidationError(
                'Each exercise needs either an exercise_id or a name + muscle_group.'
            )
        return data


class CreateWorkoutTemplateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    type = serializers.CharField(max_length=60, required=False, default='Custom')
    difficulty = serializers.ChoiceField(choices=WorkoutTemplate.DIFFICULTY_CHOICES, default='beginner')
    duration_minutes = serializers.IntegerField(required=False, min_value=1)
    calories_burn = serializers.IntegerField(required=False, min_value=0)
    exercises = CustomExerciseEntrySerializer(many=True)

    def validate_exercises(self, value):
        if not value:
            raise serializers.ValidationError('Add at least one exercise — a single exercise is fine.')
        return value
