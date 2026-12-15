from django.shortcuts import render
from django.shortcuts import HttpResponse
from django.views import View
from django.views.generic import TemplateView

from bets.models import *

# Create your views here.

class ShowSportsView(TemplateView):
    template_name = "bets/show_sports.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sports'] = Sport.objects.all()
        return context


class ShowTournametsView(TemplateView):
    template_name = "bets/show_tournamets.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tournamets'] = Tournamet.objects.all()
        return context


class ShowTeamsView(TemplateView):
    template_name = "bets/show_teams.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['teams'] = Team.objects.all()
        return context


class ShowEventsView(TemplateView):
    template_name = "bets/show_events.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['events'] = Event.objects.all()
        return context


class ShowOutcomesView(TemplateView):
    template_name = "bets/show_outcomes.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['outcomes'] = Outcome.objects.all()
        return context


class ShowBetsView(TemplateView):
    template_name = "bets/show_bets.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['bets'] = Bet.objects.all()
        return context


class ShowProfilesView(TemplateView):
    template_name = "bets/show_profiles.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profiles'] = Profile.objects.all()
        return context
