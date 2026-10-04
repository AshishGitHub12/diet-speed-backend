from datetime import timedelta

from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Exercise, WorkoutTemplate, WorkoutExercise, WorkoutSession, SetLog
from .serializers import (
    ExerciseSerializer, WorkoutTemplateSerializer, WorkoutSessionSerializer, CreateWorkoutTemplateSerializer,
)


class WorkoutTemplateListView(APIView):
    """
    GET /workouts/templates/ — the browsable workout library: every built-in
    template plus this user's own custom ones (other users' customs are never shown).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        templates = WorkoutTemplate.objects.filter(is_active=True).filter(
            Q(is_custom=False) | Q(created_by=request.user)
        ).prefetch_related('workout_exercises__exercise')
        serializer = WorkoutTemplateSerializer(templates, many=True, context={'request': request})
        return Response(serializer.data)


class WorkoutTemplateDetailView(APIView):
    """GET /workouts/templates/<id>/ — full detail (exercises grouped by muscle group) for the picker."""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            template = WorkoutTemplate.objects.prefetch_related('workout_exercises__exercise').get(
                Q(is_custom=False) | Q(created_by=request.user), pk=pk, is_active=True,
            )
        except WorkoutTemplate.DoesNotExist:
            return Response({'detail': 'Workout not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(WorkoutTemplateSerializer(template, context={'request': request}).data)


class ExerciseLibraryView(APIView):
    """GET /workouts/exercises/?q=search — for the 'build your own' picker's exercise search."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Exercise.objects.all()
        q = request.query_params.get('q')
        if q:
            qs = qs.filter(name__icontains=q)
        return Response(ExerciseSerializer(qs, many=True).data)


class CreateWorkoutTemplateView(APIView):
    """
    POST /workouts/templates/create/
    Lets a user build their own workout plan — any number of exercises,
    including just one (e.g. "just train Chest today"). Each exercise entry
    either references the shared library (`exercise_id`) or defines a brand
    new exercise inline (`name` + `muscle_group`), which is then added to the
    shared library for reuse.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateWorkoutTemplateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        exercise_entries = data['exercises']

        # Rough estimate so the picker card isn't blank — 30s/rep-set of work as a floor.
        total_sets = sum(e['target_sets'] for e in exercise_entries)
        default_duration = max(5, round(total_sets * 2.5))
        default_calories = round(total_sets * 12)

        template = WorkoutTemplate.objects.create(
            name=data['name'],
            type=data.get('type') or ('Single Exercise' if len(exercise_entries) == 1 else 'Custom'),
            difficulty=data['difficulty'],
            duration_minutes=data.get('duration_minutes') or default_duration,
            calories_burn=data.get('calories_burn') or default_calories,
            created_by=request.user,
            is_custom=True,
        )

        for order, entry in enumerate(exercise_entries):
            if entry.get('exercise_id'):
                try:
                    exercise = Exercise.objects.get(pk=entry['exercise_id'])
                except Exercise.DoesNotExist:
                    template.delete()
                    return Response({'detail': f"Exercise id {entry['exercise_id']} not found."}, status=status.HTTP_400_BAD_REQUEST)
            else:
                exercise, _ = Exercise.objects.get_or_create(
                    name=entry['name'],
                    defaults={
                        'muscle_group': entry['muscle_group'],
                        'icon': entry.get('icon') or 'fitness-outline',
                        'default_instructions': entry.get('instructions', ''),
                    },
                )

            WorkoutExercise.objects.create(
                template=template, exercise=exercise, order=order,
                target_sets=entry['target_sets'], target_reps=entry['target_reps'],
                target_weight_kg=entry['target_weight_kg'], rest_seconds=entry['rest_seconds'],
                instructions=entry.get('instructions', ''),
            )

        template.refresh_from_db()
        return Response(
            WorkoutTemplateSerializer(template, context={'request': request}).data,
            status=status.HTTP_201_CREATED,
        )


class DeleteWorkoutTemplateView(APIView):
    """POST /workouts/templates/<id>/delete/ — only the creator can remove their own custom plan."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            template = WorkoutTemplate.objects.get(pk=pk, created_by=request.user, is_custom=True)
        except WorkoutTemplate.DoesNotExist:
            return Response({'detail': 'Custom workout not found.'}, status=status.HTTP_404_NOT_FOUND)
        template.delete()
        return Response({'detail': 'Workout deleted.'})


class WeekStripView(APIView):
    """
    GET /workouts/week/ — Mon-Sun strip for the current week: which days have a
    completed session (done), which is today, based on real WorkoutSession rows
    (no fixed schedule — the user picks freely, so "done" just means they logged
    a completed workout that day).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = timezone.localdate()
        monday = today - timedelta(days=today.weekday())
        week_dates = [monday + timedelta(days=i) for i in range(7)]

        sessions = WorkoutSession.objects.filter(
            user=request.user, date__in=week_dates, status='completed'
        ).select_related('template')
        sessions_by_date = {s.date: s for s in sessions}

        # Current streak: consecutive days (ending today or yesterday) with a completed session.
        streak = 0
        cursor = today
        all_completed_dates = set(
            WorkoutSession.objects.filter(user=request.user, status='completed').values_list('date', flat=True)
        )
        # If today isn't done yet, the streak is still "alive" counting back from yesterday.
        if cursor not in all_completed_dates:
            cursor -= timedelta(days=1)
        while cursor in all_completed_dates:
            streak += 1
            cursor -= timedelta(days=1)

        days = []
        for d in week_dates:
            session = sessions_by_date.get(d)
            days.append({
                'date': d.isoformat(),
                'day': d.strftime('%a'),
                'day_number': d.day,
                'is_today': d == today,
                'done': session is not None,
                'workout_name': session.template.name if session else None,
            })

        return Response({'days': days, 'streak': streak})


class TodaySessionView(APIView):
    """GET /workouts/today/ — today's in-progress or completed session, or null if nothing started yet."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = timezone.localdate()
        session = WorkoutSession.objects.filter(user=request.user, date=today).order_by('-started_at').first()
        if not session:
            return Response(None)
        return Response(WorkoutSessionSerializer(session).data)


class StartSessionView(APIView):
    """POST /workouts/sessions/start/  body: { template_id }"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        template_id = request.data.get('template_id')
        try:
            template = WorkoutTemplate.objects.get(pk=template_id, is_active=True)
        except (WorkoutTemplate.DoesNotExist, ValueError, TypeError):
            return Response({'detail': 'Invalid workout template.'}, status=status.HTTP_400_BAD_REQUEST)

        today = timezone.localdate()
        # Resume an existing in-progress session for today+template instead of creating a duplicate.
        existing = WorkoutSession.objects.filter(
            user=request.user, date=today, template=template, status='in_progress'
        ).first()
        if existing:
            return Response(WorkoutSessionSerializer(existing).data)

        session = WorkoutSession.objects.create(user=request.user, template=template, date=today)
        return Response(WorkoutSessionSerializer(session).data, status=status.HTTP_201_CREATED)


class LogSetView(APIView):
    """
    POST /workouts/sessions/<id>/log-set/
    body: { workout_exercise_id, set_number, reps, weight_kg }
    Upserts — re-submitting the same set_number updates it (lets the user correct a typo).
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            session = WorkoutSession.objects.get(pk=pk, user=request.user, status='in_progress')
        except WorkoutSession.DoesNotExist:
            return Response({'detail': 'Active session not found.'}, status=status.HTTP_404_NOT_FOUND)

        workout_exercise_id = request.data.get('workout_exercise_id')
        set_number = request.data.get('set_number')
        reps = request.data.get('reps')
        weight_kg = request.data.get('weight_kg', 0)

        try:
            workout_exercise = WorkoutExercise.objects.get(pk=workout_exercise_id, template=session.template)
        except (WorkoutExercise.DoesNotExist, ValueError, TypeError):
            return Response({'detail': 'Invalid exercise for this session.'}, status=status.HTTP_400_BAD_REQUEST)

        if reps is None:
            return Response({'detail': 'reps is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            reps = int(reps)
            weight_kg = float(weight_kg or 0)
            set_number = int(set_number)
        except (TypeError, ValueError):
            return Response({'detail': 'reps, weight_kg and set_number must be numeric.'}, status=status.HTTP_400_BAD_REQUEST)

        set_log, _ = SetLog.objects.update_or_create(
            session=session, workout_exercise=workout_exercise, set_number=set_number,
            defaults={'reps': reps, 'weight_kg': weight_kg},
        )
        return Response(WorkoutSessionSerializer(session).data)


class FinishSessionView(APIView):
    """POST /workouts/sessions/<id>/finish/  body: { duration_seconds }"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            session = WorkoutSession.objects.get(pk=pk, user=request.user, status='in_progress')
        except WorkoutSession.DoesNotExist:
            return Response({'detail': 'Active session not found.'}, status=status.HTTP_404_NOT_FOUND)

        duration_seconds = request.data.get('duration_seconds', 0)
        try:
            duration_seconds = int(duration_seconds)
        except (TypeError, ValueError):
            duration_seconds = 0

        total_target = session.total_sets_target
        completed = session.completed_sets_count
        # Scale the template's estimated calorie burn by how much of the workout was actually done.
        completion_ratio = (completed / total_target) if total_target else 0
        calories = round(session.template.calories_burn * min(completion_ratio, 1))

        session.status = 'completed'
        session.finished_at = timezone.now()
        session.duration_seconds = duration_seconds
        session.calories_burned = calories
        session.save()

        return Response(WorkoutSessionSerializer(session).data)


class AbandonSessionView(APIView):
    """POST /workouts/sessions/<id>/abandon/ — user exits mid-workout without finishing."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            session = WorkoutSession.objects.get(pk=pk, user=request.user, status='in_progress')
        except WorkoutSession.DoesNotExist:
            return Response({'detail': 'Active session not found.'}, status=status.HTTP_404_NOT_FOUND)
        session.status = 'abandoned'
        session.save()
        return Response({'detail': 'Session abandoned.'})
