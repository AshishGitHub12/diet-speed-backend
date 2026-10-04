from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Challenge, UserChallenge, ChallengeCheckIn
from .serializers import ChallengeSerializer, UserChallengeSerializer


class ChallengeListView(APIView):
    """GET /challenges/ — every active challenge, annotated with this user's join/progress state."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        challenges = Challenge.objects.filter(is_active=True)
        # Attach each user's UserChallenge (if any) to avoid an N+1 query per challenge.
        user_challenges = UserChallenge.objects.filter(
            user=request.user, challenge__in=challenges
        ).select_related('challenge')
        by_challenge_id = {}
        for uc in user_challenges:
            by_challenge_id.setdefault(uc.challenge_id, []).append(uc)
        for c in challenges:
            c.user_challenge_list = by_challenge_id.get(c.id, [])

        serializer = ChallengeSerializer(challenges, many=True, context={'request': request})
        return Response(serializer.data)


class MyChallengesView(APIView):
    """GET /challenges/my/ — the user's joined challenges, split into active / completed."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = UserChallenge.objects.filter(user=request.user).select_related('challenge')
        active = qs.filter(status='active')
        completed = qs.filter(status='completed')
        return Response({
            'active': UserChallengeSerializer(active, many=True, context={'request': request}).data,
            'completed': UserChallengeSerializer(completed, many=True, context={'request': request}).data,
        })


class JoinChallengeView(APIView):
    """POST /challenges/<id>/join/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            challenge = Challenge.objects.get(pk=pk, is_active=True)
        except Challenge.DoesNotExist:
            return Response({'detail': 'Challenge not found.'}, status=status.HTTP_404_NOT_FOUND)

        existing = UserChallenge.objects.filter(user=request.user, challenge=challenge).first()
        if existing:
            if existing.status == 'abandoned':
                # Re-joining after leaving starts the challenge fresh.
                existing.status = 'active'
                existing.start_date = timezone.localdate()
                existing.current_streak = 0
                existing.last_checkin_date = None
                existing.completed_at = None
                existing.save()
                return Response(UserChallengeSerializer(existing, context={'request': request}).data)
            return Response({'detail': 'Already joined this challenge.'}, status=status.HTTP_400_BAD_REQUEST)

        user_challenge = UserChallenge.objects.create(user=request.user, challenge=challenge)
        return Response(
            UserChallengeSerializer(user_challenge, context={'request': request}).data,
            status=status.HTTP_201_CREATED,
        )


class LeaveChallengeView(APIView):
    """POST /challenges/<id>/leave/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            user_challenge = UserChallenge.objects.get(user=request.user, challenge_id=pk)
        except UserChallenge.DoesNotExist:
            return Response({'detail': 'You have not joined this challenge.'}, status=status.HTTP_404_NOT_FOUND)

        user_challenge.status = 'abandoned'
        user_challenge.save()
        return Response({'detail': 'Left the challenge.'})


class CheckInView(APIView):
    """
    POST /challenges/<id>/checkin/
    Marks today as done for this challenge. Builds/breaks the streak, and
    marks the challenge completed once the streak reaches its duration.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            user_challenge = UserChallenge.objects.select_related('challenge').get(
                user=request.user, challenge_id=pk, status='active'
            )
        except UserChallenge.DoesNotExist:
            return Response({'detail': 'Active challenge not found.'}, status=status.HTTP_404_NOT_FOUND)

        today = timezone.localdate()

        if user_challenge.last_checkin_date == today:
            return Response({'detail': 'Already checked in today.'}, status=status.HTTP_400_BAD_REQUEST)

        ChallengeCheckIn.objects.get_or_create(user_challenge=user_challenge, date=today)

        # Consecutive-day streak: continues if yesterday was the last check-in,
        # otherwise a missed day resets it back to 1 (today).
        if user_challenge.last_checkin_date == today - timedelta(days=1):
            user_challenge.current_streak += 1
        else:
            user_challenge.current_streak = 1

        user_challenge.longest_streak = max(user_challenge.longest_streak, user_challenge.current_streak)
        user_challenge.last_checkin_date = today

        if user_challenge.current_streak >= user_challenge.challenge.duration_days:
            user_challenge.status = 'completed'
            user_challenge.completed_at = timezone.now()

        user_challenge.save()
        return Response(UserChallengeSerializer(user_challenge, context={'request': request}).data)
