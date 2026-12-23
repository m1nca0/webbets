import time
import pyotp
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import mixins
from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.db.models import Avg, Count, Max, Min, Sum, F
from django.db import transaction
from django.http import HttpResponse, FileResponse
from docxtpl import DocxTemplate
from django.conf import settings
from openpyxl import  Workbook

from bets.models import Sport, Outcome, Bet, Event, Team, Tournamet, TournametPhoto, Profile

from bets.permissions import TotpRequired

from bets.serializers import SportSerializer, OutcomeSerializer, BetSerializer, EventSerializer, TeamSerializer, TournametSerializer, UserSerializer


class UserViewset(mixins.ListModelMixin, GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    class StatsSerializer(serializers.Serializer):
        total_users = serializers.IntegerField()
        superusers = serializers.IntegerField()
        staff = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        total = User.objects.count()
        superusers_count = User.objects.filter(is_superuser=True).count()
        staff_count = User.objects.filter(is_staff=True).count()

        stats = {
            "total_users": total,
            "superusers": superusers_count,
            "staff": staff_count,
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class SportsViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet):
    queryset = Sport.objects.all()
    serializer_class = SportSerializer
    permission_classes = [TotpRequired]
    
    class StatsSerializer(serializers.Serializer):
        team = serializers.IntegerField()
        individual = serializers.IntegerField()
        pair = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        countTypes = Sport.objects.values("type").annotate(count=Count("id"))
        counts = {item["type"]: item["count"] for item in countTypes}

        stats = {
            "team": counts.get("team", 0),
            "individual": counts.get("individual", 0),
            "pair": counts.get("pair", 0),
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class OutcomeViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet):
    queryset = Outcome.objects.all()
    serializer_class = OutcomeSerializer
    permission_classes = [TotpRequired]

    class StatsSerializer(serializers.Serializer):
        total_outcomes = serializers.IntegerField()
        completed_outcomes = serializers.IntegerField()
        pending_outcomes = serializers.IntegerField()
        winning_outcomes = serializers.IntegerField()
        losing_outcomes = serializers.IntegerField()
        average_coef = serializers.FloatField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        total = Outcome.objects.count()
        completed = Outcome.objects.filter(result__isnull=False).count()
        pending = Outcome.objects.filter(result__isnull=True).count()
        winning = Outcome.objects.filter(result=True).count()
        losing = Outcome.objects.filter(result=False).count()
        avg_coef = Outcome.objects.aggregate(avg=Avg("coef"))["avg"] or 0.0

        stats = {
            "total_outcomes": total,
            "completed_outcomes": completed,
            "pending_outcomes": pending,
            "winning_outcomes": winning,
            "losing_outcomes": losing,
            "average_coef": round(avg_coef, 2),
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    def perform_create(self, serializer):
        with transaction.atomic():
            event = Event.objects.select_for_update().get(
                pk=serializer.validated_data["event"].pk
            )
            if event.status:
                raise ValidationError({
                    "event": "Нельзя создавать исход для завершённого события."
                })
            serializer.save(event=event)

    def perform_update(self, serializer):
        with transaction.atomic():
            outcome = Outcome.objects.select_for_update().get(
                pk=serializer.instance.pk
            )
            new_result = serializer.validated_data.get("result", outcome.result)
            if outcome.result is not None and new_result != outcome.result:
                raise ValidationError("Нельзя изменить уже рассчитанный результат.")

            previous_result = outcome.result
            serializer.instance = outcome
            serializer.save()
            if previous_result is None and outcome.result is not None:
                outcome.settle_bets()

    def perform_destroy(self, instance):
        if Bet.objects.filter(outcome=instance).exists():
            raise ValidationError("Нельзя удалить исход, на который уже сделаны ставки.")
        instance.delete()

class BetViewset(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet):
    queryset = Bet.objects.all()
    serializer_class = BetSerializer

    class StatsSerializer(serializers.Serializer):
        total_bets = serializers.IntegerField()
        total_sum = serializers.FloatField()
        average_bet_sum = serializers.FloatField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        bets = self.get_queryset()
        if request.user.is_authenticated:
            bets = bets.filter(user=request.user)
        aggregates = bets.aggregate(
            total=Count("id"),
            total_sum=Sum("sum"),
            average_sum=Avg("sum"),
        )

        stats = {
            "total_bets": aggregates["total"] or 0,
            "total_sum": round(aggregates["total_sum"] or 0.0, 2),
            "average_bet_sum": round(aggregates["average_sum"] or 0.0, 2),
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    permission_classes = [TotpRequired]

    def get_queryset(self):
        queryset = self.queryset.select_related('user', 'outcome')
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if user.is_superuser:
            return queryset
        return queryset.filter(user=user)

    def perform_create(self, serializer):
        with transaction.atomic():
            outcome = Outcome.objects.select_for_update().get(
                pk=serializer.validated_data["outcome"].pk
            )
            profile, _ = Profile.objects.get_or_create(user=self.request.user)
            profile = Profile.objects.select_for_update().get(pk=profile.pk)
            amount = serializer.validated_data["sum"]

            if amount > profile.balance:
                raise ValidationError("Недостаточно средств.")

            profile.balance -= amount
            profile.save(update_fields=["balance"])
            serializer.save(
                user=self.request.user,
                outcome=outcome,
                coef=outcome.coef,
                status=Bet.Status.PENDING,
            )
        
    @action(methods=['GET'], detail=False, url_path='generate-word')
    def generate_word(self, request, *args, **kwargs):
        path = settings.BASE_DIR / 'templates' / 'bets' / "Шаблон.docx"
        doc = DocxTemplate(path)

        bets = self.get_queryset()

        name = "отчет_ставок_"
        context = {
            "item": {"username": request.user.username},
            "items": [
                {
                    "sum": b.sum,
                    "coef": b.coef,
                    "sumcoef": b.coef * b.sum,
                    "outcome": b.outcome,
                    "status": b.status,
                    "username": b.user
                 }
                for b in bets
            ]
        }

        doc.render(context)

        import io
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        response =  FileResponse(
            buffer,
            as_attachment=True,
            filename=f"{name}.docx"
        )
        return response

class EventViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [TotpRequired]

    class StatsSerializer(serializers.Serializer):
        total_events = serializers.IntegerField()
        finished_events = serializers.IntegerField()
        total_goals = serializers.IntegerField()
        average_goals = serializers.FloatField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        total = Event.objects.count()
        finished = Event.objects.filter(score_home__gt=0) | Event.objects.filter(score_away__gt=0)
        finished = finished.distinct().count()
        goals_agg = Event.objects.aggregate(
            total=Sum(F("score_home") + F("score_away"))
        )
        total_goals = goals_agg["total"] or 0
        average_goals = round(total_goals / total, 2) if total > 0 else 0.0

        stats = {
            "total_events": total,
            "finished_events": finished,
            "total_goals": total_goals,
            "average_goals": average_goals,
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class TeamViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [TotpRequired]

    class StatsSerializer(serializers.Serializer):
        total_teams = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        total = Team.objects.count()

        stats = {
            "total_teams": total,
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class TournametViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    GenericViewSet):
    queryset = Tournamet.objects.prefetch_related("photos")
    serializer_class = TournametSerializer
    permission_classes = [TotpRequired]

    class StatsSerializer(serializers.Serializer):
        total_tournaments = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        total = Tournamet.objects.count()

        stats = {
            "total_tournaments": total,
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    def perform_create(self, serializer):
        tournamet = serializer.save()
        self._save_photos(tournamet)

    def perform_update(self, serializer):
        tournamet = serializer.save()
        self._save_photos(tournamet)

    def _save_photos(self, tournamet):
        photos = self.request.FILES.getlist("pictures")
        if not photos and self.request.FILES.get("picture"):
            photos = [self.request.FILES["picture"]]
        for photo in photos:
            TournametPhoto.objects.create(tournamet=tournamet, picture=photo)

class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    class StatsSerializer(serializers.Serializer):
        total_profiles = serializers.IntegerField()
        admin_profiles = serializers.IntegerField()
        client_profiles = serializers.IntegerField()
        undefined_profiles = serializers.IntegerField()

    @action(
        detail=False,
        url_path="refresh-totp",
        methods=["POST"], 
        permission_classes=[IsAuthenticated],
    )
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()
        request.session["totp_activated"] = False
        request.session.pop("totp_timeout", None)

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url  = k.provisioning_uri(name=self.request.user.username, issuer_name="Система отмечания")
        return Response({
            "url": url
        })

    @action(
        detail=False,
        url_path="validate-totp",
        methods=["POST"],
        permission_classes=[IsAuthenticated],
    )
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()
        
        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        
        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session["totp_timeout"] = time.time() + 300
            return Response({'status': 'ok'})

        request.session["totp_activated"] = False
        request.session.pop("totp_timeout", None)
        return Response({'status': 'resticted'})
    
    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        total = Profile.objects.count()
        admin = Profile.objects.filter(role=Profile.Role.admin).count()
        client = Profile.objects.filter(role=Profile.Role.client).count()
        undefined = Profile.objects.filter(role=Profile.Role.undefined).count()

        stats = {
            "total_profiles": total,
            "admin_profiles": admin,
            "client_profiles": client,
            "undefined_profiles": undefined,
        }

        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated,
            'is_superuser': bool(
                self.request.user.is_authenticated
                and self.request.user.is_superuser
            ),
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role,
                "balance": self.request.user.profile.balance,
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)

    @action(detail=False, url_path="register", methods=['POST'])
    def register(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']
        User.objects.create_user(
        )
        pass

    @action(detail=False, url_path="activate_user", methods=['POST'])
    def activate_user(self, *args, **kwargs):
        pass