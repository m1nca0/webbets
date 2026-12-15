from django.conf import settings
from debug_toolbar.toolbar import debug_toolbar_urls
from django.conf.urls.static import static


from django.contrib import admin
from django.urls import path, include

from rest_framework.routers import DefaultRouter

from bets import views
from bets.api import SportsViewset, OutcomeViewset, BetViewset, EventViewset, TeamViewset, TournametViewset, UserViewset, ProfileViewSet

router = DefaultRouter()
router.register('sports', SportsViewset, basename='sports')
router.register('outcome', OutcomeViewset, basename='outcome')
router.register('bet', BetViewset, basename='bet')
router.register('bets', BetViewset, basename='bets')
router.register('event', EventViewset, basename='event')
router.register('team', TeamViewset, basename='team')
router.register('tournamet', TournametViewset, basename='tournamet')
router.register('users', UserViewset, basename='users')
router.register('profile', ProfileViewSet, basename='profile')


urlpatterns = [
    path('sports/', views.ShowSportsView.as_view()),
    path('tournamets/', views.ShowTournametsView.as_view()),
    path('teams/', views.ShowTeamsView.as_view()),
    path('events/', views.ShowEventsView.as_view()),
    path('outcomes/', views.ShowOutcomesView.as_view()),
    path('bets/', views.ShowBetsView.as_view()),
    path('profiles/', views.ShowProfilesView.as_view()),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT) \
+ static(settings.STATIC_URL, document_root = settings.STATIC_ROOT) \
+ debug_toolbar_urls()