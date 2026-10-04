from django.core.management.base import BaseCommand
from workouts.models import Exercise, WorkoutTemplate, WorkoutExercise

EXERCISES = [
    # name, muscle_group, icon, default_instructions
    ('Push Ups', 'Chest', 'fitness-outline', 'Keep body straight. Lower chest to floor, push back up.'),
    ('Dumbbell Press', 'Chest', 'barbell-outline', 'Lie flat. Press dumbbells up until arms extended, lower slowly.'),
    ('Pull Ups', 'Back', 'git-pull-request-outline', 'Hang from bar. Pull up until chin is above the bar.'),
    ('Dumbbell Row', 'Back', 'barbell-outline', 'Bend forward, pull dumbbell to hip. Keep back straight.'),
    ('Squats', 'Legs', 'accessibility-outline', 'Feet shoulder-width. Lower until thighs parallel, drive up.'),
    ('Lunges', 'Legs', 'footsteps-outline', 'Step forward, lower back knee toward ground, return to standing.'),
    ('Shoulder Press', 'Shoulders', 'barbell-outline', 'Press dumbbells overhead until arms fully extended, lower slowly.'),
    ('Plank', 'Core', 'remove-outline', 'Hold body in straight line. Engage core throughout.'),
    ('Crunches', 'Core', 'sync-outline', 'Lie on back, curl upper body toward knees, lower slowly.'),
    ('Jumping Jacks', 'Cardio', 'walk-outline', 'Jump feet apart while raising arms overhead, return to start.'),
    ('Burpees', 'Cardio', 'flash-outline', 'Drop to a push-up, jump feet in, explode up into a jump.'),
    ('Mountain Climbers', 'Core', 'trending-up-outline', 'In plank position, drive knees alternately toward chest quickly.'),
]

# (exercise_name, target_sets, target_reps, target_weight_kg, rest_seconds)
FULL_BODY_STRENGTH = [
    ('Push Ups', 3, 15, 0, 60),
    ('Dumbbell Press', 3, 12, 10, 90),
    ('Pull Ups', 3, 8, 0, 90),
    ('Dumbbell Row', 3, 12, 8, 60),
    ('Squats', 3, 15, 0, 90),
    ('Lunges', 3, 12, 0, 60),
    ('Shoulder Press', 3, 12, 8, 90),
    ('Plank', 3, 30, 0, 45),
    ('Crunches', 3, 20, 0, 45),
]

UPPER_BODY_BLAST = [
    ('Push Ups', 4, 15, 0, 60),
    ('Dumbbell Press', 4, 10, 12, 90),
    ('Pull Ups', 3, 8, 0, 90),
    ('Dumbbell Row', 3, 12, 10, 60),
    ('Shoulder Press', 3, 10, 10, 90),
]

LOWER_BODY_POWER = [
    ('Squats', 4, 15, 0, 90),
    ('Lunges', 3, 15, 0, 60),
    ('Plank', 3, 45, 0, 45),
]

CARDIO_BURN = [
    ('Jumping Jacks', 4, 30, 0, 30),
    ('Burpees', 3, 12, 0, 45),
    ('Mountain Climbers', 3, 20, 0, 30),
]

CORE_CRUSHER = [
    ('Plank', 4, 45, 0, 45),
    ('Crunches', 4, 20, 0, 30),
    ('Mountain Climbers', 3, 20, 0, 30),
]

TEMPLATES = [
    {
        'name': 'Full Body Strength', 'type': 'Strength Training', 'duration_minutes': 50,
        'difficulty': 'intermediate', 'calories_burn': 380, 'plan': FULL_BODY_STRENGTH,
    },
    {
        'name': 'Upper Body Blast', 'type': 'Strength Training', 'duration_minutes': 40,
        'difficulty': 'intermediate', 'calories_burn': 320, 'plan': UPPER_BODY_BLAST,
    },
    {
        'name': 'Lower Body Power', 'type': 'Strength Training', 'duration_minutes': 35,
        'difficulty': 'beginner', 'calories_burn': 280, 'plan': LOWER_BODY_POWER,
    },
    {
        'name': 'Cardio Burn', 'type': 'Cardio', 'duration_minutes': 25,
        'difficulty': 'advanced', 'calories_burn': 350, 'plan': CARDIO_BURN,
    },
    {
        'name': 'Core Crusher', 'type': 'Core', 'duration_minutes': 20,
        'difficulty': 'beginner', 'calories_burn': 180, 'plan': CORE_CRUSHER,
    },
]


class Command(BaseCommand):
    help = 'Seeds the exercise library and a starter set of workout templates.'

    def handle(self, *args, **options):
        exercises_by_name = {}
        created_exercises = 0
        for name, muscle_group, icon, instructions in EXERCISES:
            exercise, created = Exercise.objects.get_or_create(
                name=name,
                defaults={'muscle_group': muscle_group, 'icon': icon, 'default_instructions': instructions},
            )
            exercises_by_name[name] = exercise
            if created:
                created_exercises += 1

        created_templates = 0
        for data in TEMPLATES:
            template, created = WorkoutTemplate.objects.get_or_create(
                name=data['name'],
                defaults={
                    'type': data['type'], 'duration_minutes': data['duration_minutes'],
                    'difficulty': data['difficulty'], 'calories_burn': data['calories_burn'],
                },
            )
            if created:
                created_templates += 1
                for order, (ex_name, sets, reps, weight, rest) in enumerate(data['plan']):
                    WorkoutExercise.objects.create(
                        template=template, exercise=exercises_by_name[ex_name], order=order,
                        target_sets=sets, target_reps=reps, target_weight_kg=weight, rest_seconds=rest,
                    )

        self.stdout.write(self.style.SUCCESS(
            f'Done. Exercises created: {created_exercises}. Templates created: {created_templates}.'
        ))
