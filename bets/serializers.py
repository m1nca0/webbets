from rest_framework import serializers
from bets.models import Sport
from bets.models import Outcome
from bets.models import Bet
from bets.models import Event
from bets.models import Team
from bets.models import Tournamet
from bets.models import TournametPhoto
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']

class SportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sport
        fields = ['id', 'name', 'type']
        
    

class OutcomeSerializer(serializers.ModelSerializer):
    event_name = serializers.SerializerMethodField()

    class Meta:
        model = Outcome
        fields = ['id', 'type', 'coef', 'result', 'status', 'event', 'event_name']

    def get_event_name(self, obj):
        event = obj.event
        if event is None:
            return ""
        teams = " vs ".join(
            name for name in (
                event.home_team.name if event.home_team else "",
                event.away_team.name if event.away_team else "",
            ) if name
        )
        parts = [
            event.tournamet.name if event.tournamet else "",
            teams,
        ]
        return " — ".join(part for part in parts if part)

class BetSerializer(serializers.ModelSerializer):
    outcome_name = serializers.SerializerMethodField()
    user_name = serializers.CharField(source='user.username', read_only=True, allow_null=True)

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        if request and not request.user.is_superuser:
            fields['user'].read_only = True
        return fields

    def validate_sum(self, value):
        if value <= 0:
            raise serializers.ValidationError("Сумма ставки должна быть больше нуля.")
        return value

    def validate_outcome(self, outcome):
        if not outcome.status or outcome.result is not None:
            raise serializers.ValidationError("Этот исход сейчас недоступен для ставок.")
        if outcome.coef <= 0:
            raise serializers.ValidationError("Коэффициент исхода должен быть больше нуля.")
        return outcome

    class Meta:
        model = Bet
        fields = [
            'id', 'sum', 'outcome', 'outcome_name', 'user', 'user_name',
            'coef', 'status',
        ]
        read_only_fields = ['coef', 'status']

    def get_outcome_name(self, obj):
        outcome = obj.outcome
        if outcome is None:
            return ""
        event_name = OutcomeSerializer().get_event_name(outcome)
        return " — ".join(part for part in (outcome.type, event_name) if part)

class EventSerializer(serializers.ModelSerializer):
    tournamet_name = serializers.CharField(source='tournamet.name', read_only=True, allow_null=True)
    home_team_name = serializers.CharField(source='home_team.name', read_only=True, allow_null=True)
    away_team_name = serializers.CharField(source='away_team.name', read_only=True, allow_null=True)

    class Meta:
        model = Event
        fields = [
            'id', 'status', 'score_home', 'score_away',
            'tournamet', 'tournamet_name', 'home_team', 'home_team_name',
            'away_team', 'away_team_name',
        ]

class TeamSerializer(serializers.ModelSerializer):
    sport_name = serializers.CharField(source='sport.name', read_only=True, allow_null=True)

    class Meta:
        model = Team
        fields = ['id', 'name', 'sport', 'sport_name', 'picture']

class TournametPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TournametPhoto
        fields = ['id', 'picture']


class TournametSerializer(serializers.ModelSerializer):
    sport_name = serializers.CharField(source='sport.name', read_only=True, allow_null=True)
    photos = TournametPhotoSerializer(many=True, read_only=True)
    picture = serializers.SerializerMethodField()

    class Meta:
        model = Tournamet
        fields = ['id', 'name', 'sport', 'sport_name', 'country', 'picture', 'photos']

    def get_picture(self, obj):
        photo = next(iter(obj.photos.all()), None)
        if photo is None:
            return None
        return TournametPhotoSerializer(photo, context=self.context).data['picture']