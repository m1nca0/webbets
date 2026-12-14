from django.contrib import admin
from bets.models import Bet, Outcome, Sport, Team, Tournamet, TournametPhoto, Event, Profile
# Register your models here.

@admin.register(Bet)
class BetAdmin(admin.ModelAdmin):
    list_display = ["id", "sum", "outcome", "user"]

@admin.register(Outcome)
class OutcomeAdmin(admin.ModelAdmin):
    list_display = ["id", "type", "coef", "result", "status", "event"]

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
    list_display = ["id", "user", "role"]
