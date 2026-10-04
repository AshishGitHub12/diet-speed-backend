from rest_framework import serializers
from .models import Challenge, UserChallenge, ChallengeCheckIn


class ChallengeSerializer(serializers.ModelSerializer):
    participants = serializers.IntegerField(source='participants_count', read_only=True)
    # Populated per-request in the view (needs request.user), not derivable from the model alone.
    joined = serializers.SerializerMethodField()
    user_challenge_id = serializers.SerializerMethodField()
    current_streak = serializers.SerializerMethodField()
    progress_percent = serializers.SerializerMethodField()
    checked_in_today = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    class Meta:
        model = Challenge
        fields = [
            'id', 'title', 'description', 'icon', 'duration_days', 'difficulty',
            'participants', 'joined', 'user_challenge_id', 'current_streak',
            'progress_percent', 'checked_in_today', 'status',
        ]

    def _user_challenge(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        # Prefetched as `user_challenge_list` by the view to avoid N+1 queries.
        prefetched = getattr(obj, 'user_challenge_list', None)
        if prefetched is not None:
            return prefetched[0] if prefetched else None
        return UserChallenge.objects.filter(user=request.user, challenge=obj).first()

    def get_joined(self, obj):
        return self._user_challenge(obj) is not None

    def get_user_challenge_id(self, obj):
        uc = self._user_challenge(obj)
        return uc.id if uc else None

    def get_current_streak(self, obj):
        uc = self._user_challenge(obj)
        return uc.current_streak if uc else 0

    def get_progress_percent(self, obj):
        uc = self._user_challenge(obj)
        return uc.progress_percent if uc else 0

    def get_checked_in_today(self, obj):
        uc = self._user_challenge(obj)
        return uc.checked_in_today if uc else False

    def get_status(self, obj):
        uc = self._user_challenge(obj)
        return uc.status if uc else None


class UserChallengeSerializer(serializers.ModelSerializer):
    challenge = ChallengeSerializer(read_only=True)
    end_date = serializers.DateField(read_only=True)
    progress_percent = serializers.IntegerField(read_only=True)
    checked_in_today = serializers.BooleanField(read_only=True)
    days_elapsed = serializers.IntegerField(read_only=True)

    class Meta:
        model = UserChallenge
        fields = [
            'id', 'challenge', 'status', 'joined_at', 'start_date', 'end_date',
            'current_streak', 'longest_streak', 'last_checkin_date',
            'progress_percent', 'checked_in_today', 'days_elapsed',
        ]


class ChallengeCheckInSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChallengeCheckIn
        fields = ['id', 'date', 'created_at']
