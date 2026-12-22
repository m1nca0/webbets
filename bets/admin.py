from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import transaction
from bets.models import Bet, Outcome, Sport, Team, Tournamet, TournametPhoto, Event, Profile
# Register your models here.

@admin.register(Bet)
class BetAdmin(admin.ModelAdmin):
    list_display = ["id", "sum", "coef", "status", "outcome", "user"]

    def has_add_permission(self, request):
        return False

    def has_view_permission(self, request, obj=None):
        return super().has_view_permission(request, obj)

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Outcome)
class OutcomeAdmin(admin.ModelAdmin):
    list_display = ["id", "type", "coef", "result", "status", "event"]
    actions = None

    def save_model(self, request, obj, form, change):
        with transaction.atomic():
            previous_result = None
            if change:
                previous_result = Outcome.objects.select_for_update().get(
                    pk=obj.pk
                ).result
                if previous_result is not None and obj.result != previous_result:
                    raise ValidationError("Нельзя изменить уже рассчитанный результат.")

            super().save_model(request, obj, form, change)
            if previous_result is None and obj.result is not None:
                obj.settle_bets()

    def has_delete_permission(self, request, obj=None):
        if obj is not None and Bet.objects.filter(outcome=obj).exists():
            return False
        return super().has_delete_permission(request, obj)

@admin.register(Sport)
class SportAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "type"]

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["id", "status", "score_home", "score_away", "tournamet", "home_team", "away_team"]

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "sport"]

class TournametPhotoInline(admin.TabularInline):
    model = TournametPhoto
    extra = 0

@admin.register(Tournamet)
class TournametAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "sport", "country"]
    inlines = [TournametPhotoInline]
    
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "role", "balance"]
