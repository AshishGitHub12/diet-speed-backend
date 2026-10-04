from django.core.management.base import BaseCommand
from challenges.models import Challenge

CHALLENGES = [
    {
        'title': '7-Day Water Challenge',
        'description': 'Drink 8 glasses of water every day for 7 days.',
        'icon': '💧', 'duration_days': 7, 'difficulty': 'Easy',
    },
    {
        'title': '30-Day Weight Loss',
        'description': 'Follow a structured diet and workout plan to lose weight in 30 days.',
        'icon': '⚖️', 'duration_days': 30, 'difficulty': 'Medium',
    },
    {
        'title': '10K Steps Daily',
        'description': 'Walk at least 10,000 steps every day for 14 days.',
        'icon': '👟', 'duration_days': 14, 'difficulty': 'Medium',
    },
    {
        'title': 'No Sugar Week',
        'description': 'Avoid all added sugars for 7 days. Reset your cravings!',
        'icon': '🚫', 'duration_days': 7, 'difficulty': 'Hard',
    },
    {
        'title': 'Morning Workout',
        'description': 'Complete a 20-minute workout every morning for 21 days.',
        'icon': '🏋️', 'duration_days': 21, 'difficulty': 'Medium',
    },
    {
        'title': 'Protein Goal',
        'description': 'Hit your daily protein target every day for 14 days.',
        'icon': '🥩', 'duration_days': 14, 'difficulty': 'Easy',
    },
]


class Command(BaseCommand):
    help = 'Seeds the challenges table with the default set of challenges.'

    def handle(self, *args, **options):
        created_count = 0
        for data in CHALLENGES:
            _, created = Challenge.objects.get_or_create(title=data['title'], defaults=data)
            if created:
                created_count += 1
        self.stdout.write(self.style.SUCCESS(
            f'Done. Created {created_count} new challenge(s), {len(CHALLENGES) - created_count} already existed.'
        ))
