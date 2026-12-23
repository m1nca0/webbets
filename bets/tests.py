import tempfile
import time
from decimal import Decimal

from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from bets.models import Bet, Outcome, Sport, Team, Tournamet, Event
from django.contrib.auth.models import User
from model_bakery import baker
import pyotp
from rest_framework.test import APIClient
# Create your tests here.


def activate_totp_session(client):
    session = client.session
    session["totp_activated"] = True
    session["totp_timeout"] = time.time() + 30
    session.save()


class ProfileLoginTestCase(TestCase):
    def test_login_with_valid_credentials_sets_session(self):
        user = User.objects.create_user(username="login-test", password="correct-password")

        response = self.client.post(
            "/api/profile/login/",
            {"username": user.username, "password": "correct-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

        profile_response = self.client.get("/api/profile/me/")
        self.assertEqual(profile_response.status_code, 200)
        self.assertTrue(profile_response.json()["is_authenticated"])
        self.assertEqual(profile_response.json()["username"], user.username)
        self.assertIsNone(profile_response.json()["group"])

    def test_login_with_invalid_credentials_returns_forbidden(self):
        User.objects.create_user(username="login-test", password="correct-password")

        response = self.client.post(
            "/api/profile/login/",
            {"username": "login-test", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(response.json()["success"])


class ProfileAccessFlagsTestCase(TestCase):
    def test_me_reports_superuser_access_for_route_guard(self):
        user = User.objects.create_user(username="regular-user", password="password")
        self.client.force_login(user)
        response = self.client.get("/api/profile/me/")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["is_superuser"])

        administrator = User.objects.create_superuser(
            username="route-admin",
            email="route-admin@example.com",
            password="password",
        )
        self.client.force_login(administrator)
        response = self.client.get("/api/profile/me/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_superuser"])


class BetCreationTestCase(TestCase):
    def test_new_bet_uses_authenticated_user_instead_of_submitted_user(self):
        creator = User.objects.create_user(username="bet-creator", password="password")
        another_user = User.objects.create_user(username="another-user", password="password")
        outcome = baker.make(Outcome)
        self.client.force_login(creator)
        creator.profile.totp_key = pyotp.random_base32()
        creator.profile.save()

        totp_response = self.client.post(
            "/api/profile/validate-totp/",
            {"key": pyotp.TOTP(creator.profile.totp_key).now()},
            format="json",
        )
        self.assertEqual(totp_response.status_code, 200)
        self.assertEqual(totp_response.json()["status"], "ok")

        response = self.client.post(
            "/api/bets/",
            {
                "sum": 25,
                "outcome": outcome.id,
                "user": another_user.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.content)
        bet = Bet.objects.get(pk=response.json()["id"])
        self.assertEqual(bet.user, creator)

    def test_authenticated_user_cannot_create_bet_without_totp(self):
        creator = User.objects.create_user(username="bet-no-totp", password="password")
        outcome = baker.make(Outcome)
        self.client.force_login(creator)

        response = self.client.post(
            "/api/bets/",
            {"sum": 25, "outcome": outcome.id},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Bet.objects.exists())

    def test_expired_totp_cannot_create_bet(self):
        creator = User.objects.create_user(username="bet-expired-totp", password="password")
        outcome = baker.make(Outcome)
        self.client.force_login(creator)
        session = self.client.session
        session["totp_activated"] = True
        session["totp_timeout"] = time.time() - 1
        session.save()

        response = self.client.post(
            "/api/bets/",
            {"sum": 25, "outcome": outcome.id},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Bet.objects.exists())

    def test_other_records_also_require_totp_for_creation(self):
        creator = User.objects.create_user(username="sport-no-totp", password="password")
        self.client.force_login(creator)

        response = self.client.post(
            "/api/sports/",
            {"name": "Football", "type": "team"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Sport.objects.exists())

    def test_authenticated_user_cannot_edit_records_without_totp(self):
        creator = User.objects.create_user(username="edit-no-totp", password="password")
        sport = baker.make(Sport, name="Original")
        self.client.force_login(creator)

        response = self.client.put(
            f"/api/sports/{sport.id}/",
            {"name": "Changed", "type": sport.type},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        sport.refresh_from_db()
        self.assertEqual(sport.name, "Original")

    def test_anonymous_user_cannot_create_bet(self):
        outcome = baker.make(Outcome)

        response = self.client.post(
            "/api/bets/",
            {"sum": 25, "outcome": outcome.id},
            format="json",
        )

        self.assertEqual(response.status_code, 403)


class BetBalanceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="balance-user", password="password")
        self.client.force_login(self.user)
        activate_totp_session(self.client)
        self.outcome = baker.make(Outcome, coef=2.5, result=None, status=True)

    def place_bet(self, amount="25.00"):
        return self.client.post(
            "/api/bets/",
            {"sum": amount, "outcome": self.outcome.id},
            format="json",
        )

    def test_placing_bet_debits_balance_and_stores_odds(self):
        response = self.place_bet()

        self.assertEqual(response.status_code, 201, response.content)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.balance, Decimal("975.00"))

        bet = Bet.objects.get(pk=response.json()["id"])
        self.assertEqual(bet.coef, Decimal("2.50"))
        self.assertEqual(bet.status, Bet.Status.PENDING)

    def test_bet_is_rejected_when_balance_is_insufficient(self):
        self.user.profile.balance = Decimal("10.00")
        self.user.profile.save(update_fields=["balance"])

        response = self.place_bet()

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Bet.objects.exists())
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.balance, Decimal("10.00"))

    def test_winning_bet_pays_once_using_stored_odds(self):
        response = self.place_bet()
        bet = Bet.objects.get(pk=response.json()["id"])
        self.outcome.coef = 3.0
        self.outcome.save(update_fields=["coef"])

        response = self.client.patch(
            f"/api/outcome/{self.outcome.id}/",
            {"result": True},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200, response.content)
        self.user.profile.refresh_from_db()
        bet.refresh_from_db()
        self.assertEqual(self.user.profile.balance, Decimal("1037.50"))
        self.assertEqual(bet.status, Bet.Status.WON)

        self.client.patch(
            f"/api/outcome/{self.outcome.id}/",
            {"result": True},
            content_type="application/json",
        )
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.balance, Decimal("1037.50"))

    def test_losing_bet_is_not_paid_out(self):
        self.place_bet()

        response = self.client.patch(
            f"/api/outcome/{self.outcome.id}/",
            {"result": False},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200, response.content)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.balance, Decimal("975.00"))
        self.assertEqual(
            Bet.objects.get(outcome=self.outcome).status,
            Bet.Status.LOST,
        )


class BetVisibilityTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bet-user", password="password")
        self.other_user = User.objects.create_user(username="other-bet-user", password="password")
        self.admin = User.objects.create_superuser(username="bet-admin", password="password")
        self.own_bet = baker.make(Bet, user=self.user)
        self.other_bet = baker.make(Bet, user=self.other_user)

    def test_user_only_sees_their_own_bets(self):
        self.client.force_login(self.user)

        response = self.client.get("/api/bets/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual([bet["id"] for bet in response.json()], [self.own_bet.id])
        self.assertEqual(
            self.client.get(f"/api/bets/{self.other_bet.id}/").status_code,
            404,
        )

    def test_superuser_sees_all_users_bets(self):
        self.client.force_login(self.admin)

        response = self.client.get("/api/bets/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            {bet["id"] for bet in response.json()},
            {self.own_bet.id, self.other_bet.id},
        )

    def test_anonymous_user_sees_no_bets(self):
        response = self.client.get("/api/bets/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_stats_only_include_authenticated_users_bets(self):
        self.own_bet.sum = 25
        self.own_bet.save()
        self.other_bet.sum = 75
        self.other_bet.save()
        self.client.force_login(self.user)

        response = self.client.get("/api/bets/stats/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "total_bets": 1,
            "total_sum": 25,
            "average_bet_sum": 25,
        })

    def test_superuser_stats_only_include_their_own_bets(self):
        baker.make(Bet, user=self.admin, sum=40)
        self.client.force_login(self.admin)

        response = self.client.get("/api/bets/stats/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "total_bets": 1,
            "total_sum": 40,
            "average_bet_sum": 40,
        })

    def test_anonymous_user_gets_empty_bet_stats(self):
        response = self.client.get("/api/bets/stats/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "total_bets": 0,
            "total_sum": 0,
            "average_bet_sum": 0,
        })


class BetsViewTestCase(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username="test-admin", password="test-password")
        self.client.force_login(self.admin)
        activate_totp_session(self.client)

    def test_list(self):
        self.assertEqual(1,1)

    def test_get_list(self):
        r = self.client.get('/api/bets')
        print(r)

    def test_get_list_bets(self):
        sport = Sport.objects.create(
            name = "Футбол",
            type = "team"
        )
        team1 = Team.objects.create(
            name = "Спартак",
            sport = sport
        )
        team2 = Team.objects.create(
            name = "Зенит",
            sport = sport
        )
        tournamet = Tournamet.objects.create(
            name = "ЧМ",
            sport = sport,
            country = "Russia"
        )
        event = Event.objects.create(
            status = True, 
            score_home = 1, 
            score_away = 3, 
            tournamet = tournamet, 
            home_team = team1, 
            away_team = team2
        )
        outcome = Outcome.objects.create(
            type="win", 
            coef=3.0,
            result=True, 
            status=True, 
            event=event
        )
        user = User.objects.create(username="testuser")
        bet = Bet.objects.create(
            sum=1000.0, 
            outcome=outcome, 
            user=user
        )

        r = self.client.get('/api/bets/')
        data = r.json()
        print(data)
        assert 'coef' in data[0]
        assert Decimal(data[0]['sum']) == bet.sum
        assert bet.outcome.id == data[0]['outcome']
        assert bet.user.id == data[0]['user']
        assert bet.id == data[0]['id']
        assert len(data) == 1

    def test_get_list_outcome(self):
        sport = Sport.objects.create(
            name = "Футбол",
            type = "team"
        )
        team1 = Team.objects.create(
            name = "Спартак",
            sport = sport
        )
        team2 = Team.objects.create(
            name = "Зенит",
            sport = sport
        )
        tournamet = Tournamet.objects.create(
            name = "ЧМ",
            sport = sport,
            country = "Russia"
        )
        event = Event.objects.create(
            status = True, 
            score_home = 1, 
            score_away = 3, 
            tournamet = tournamet, 
            home_team = team1, 
            away_team = team2
        )
        outcome = Outcome.objects.create(
            type="win",
            coef=3.0,
            result=True, 
            status=True, 
            event=event
        )

        r = self.client.get('/api/outcome/')
        data = r.json()
        print(data)
        assert outcome.type == data[0]['type']
        assert outcome.coef == data[0]['coef']
        assert outcome.result == data[0]['result']
        assert outcome.status == data[0]['status']
        assert outcome.event.id == data[0]['event']
        assert outcome.id == data[0]['id']
        assert len(data) == 1

    def test_get_list_sports(self):
        sport = Sport.objects.create(name="Футбол", type="team")

        r = self.client.get('/api/sports/')
        data = r.json()

        assert len(data) == 1
        assert data[0]['id'] == sport.id
        assert data[0]['name'] == sport.name
        assert data[0]['type'] == sport.type

    def test_get_list_teams(self):
        sport = Sport.objects.create(name="Футбол", type="team")
        team = Team.objects.create(name="Спартак", sport=sport)

        r = self.client.get('/api/team/')
        data = r.json()


        assert len(data) == 1
        assert data[0]['id'] == team.id
        assert data[0]['name'] == team.name
        assert data[0]['sport'] == sport.id

    def test_get_list_tournamets(self):
        sport = Sport.objects.create(name="Футбол", type="team")
        tournamet = Tournamet.objects.create(
            name="ЧМ",
            sport=sport,
            country="Russia",
        )

        r = self.client.get('/api/tournamet/')
        data = r.json()

        assert len(data) == 1
        assert data[0]['id'] == tournamet.id
        assert data[0]['name'] == tournamet.name
        assert data[0]['sport'] == sport.id
        assert data[0]['country'] == tournamet.country

    def test_get_list_events(self):
        sport = Sport.objects.create(name="Футбол", type="team")
        team1 = Team.objects.create(name="Спартак", sport=sport)
        team2 = Team.objects.create(name="Зенит", sport=sport)
        tournamet = Tournamet.objects.create(
            name="ЧМ",
            sport=sport,
            country="Russia",
        )
        event = Event.objects.create(
            status=True,
            score_home=1,
            score_away=3,
            tournamet=tournamet,
            home_team=team1,
            away_team=team2,
        )

        r = self.client.get('/api/event/')
        data = r.json() 

        assert len(data) == 1
        assert data[0]['id'] == event.id
        assert data[0]['status'] == event.status
        assert data[0]['score_home'] == event.score_home
        assert data[0]['score_away'] == event.score_away
        assert data[0]['tournamet'] == tournamet.id
        assert data[0]['home_team'] == team1.id
        assert data[0]['away_team'] == team2.id

    def test_create_list_bets(self):
        sport = baker.make(Sport)
        team1 = baker.make(Team, sport=sport)
        team2 = baker.make(Team, sport=sport)
        tournamet = baker.make(Tournamet, sport=sport)
        event = baker.make(Event, tournamet=tournamet, home_team=team1, away_team=team2)
        outcome = baker.make(Outcome, event=event, coef=3.0)
        user = baker.make(User)
        bet = baker.make(Bet, outcome=outcome, user=user)

        r = self.client.get('/api/bets/')
        data = r.json()
        print(data)
        assert 'coef' in data[0]
        assert Decimal(data[0]['sum']) == bet.sum
        assert bet.outcome.id == data[0]['outcome']
        assert bet.user.id == data[0]['user']
        assert bet.id == data[0]['id']
        assert len(data) == 1

    def test_create_list_outcome(self):
        sport = baker.make(Sport)
        team1 = baker.make(Team, sport=sport)
        team2 = baker.make(Team, sport=sport)
        tournamet = baker.make(Tournamet, sport=sport)
        event = baker.make(Event, tournamet=tournamet, home_team=team1, away_team=team2)
        outcome = baker.make(Outcome, event=event, coef=2.5)

        r = self.client.get('/api/outcome/')
        data = r.json()
        print(data)
        assert outcome.type == data[0]['type']
        assert outcome.coef == data[0]['coef']
        assert outcome.result == data[0]['result']
        assert outcome.status == data[0]['status']
        assert outcome.event.id == data[0]['event']
        assert outcome.id == data[0]['id']
        assert len(data) == 1

    def test_create_outcome_rejects_finished_event(self):
        event = baker.make(Event, status=True)

        response = self.client.post(
            "/api/outcome/",
            {"type": "Победа", "coef": 1.5, "event": event.id},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Outcome.objects.exists())

    def test_create_outcome_allows_unfinished_event(self):
        event = baker.make(Event, status=False)

        response = self.client.post(
            "/api/outcome/",
            {"type": "Победа", "coef": 1.5, "event": event.id},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(Outcome.objects.get().event, event)

    def test_outcome_result_cannot_be_changed_after_settlement(self):
        outcome = baker.make(Outcome, result=True)

        response = self.client.put(
            f"/api/outcome/{outcome.id}/",
            {
                "type": outcome.type,
                "coef": outcome.coef,
                "result": False,
                "status": outcome.status,
                "event": outcome.event_id,
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        outcome.refresh_from_db()
        self.assertIs(outcome.result, True)

    def test_create_list_sports(self):
        sport = baker.make(Sport)

        r = self.client.get('/api/sports/')
        data = r.json()

        assert len(data) == 1
        assert data[0]['id'] == sport.id
        assert data[0]['name'] == sport.name
        assert data[0]['type'] == sport.type

    def test_create_list_teams(self):
        sport = baker.make(Sport)
        team = baker.make(Team, sport=sport)

        r = self.client.get('/api/team/')
        data = r.json()


        assert len(data) == 1
        assert data[0]['id'] == team.id
        assert data[0]['name'] == team.name
        assert data[0]['sport'] == sport.id

    def test_create_list_tournamets(self):
        sport = baker.make(Sport)
        tournamet = baker.make(Tournamet, sport=sport)

        r = self.client.get('/api/tournamet/')
        data = r.json()

        assert len(data) == 1
        assert data[0]['id'] == tournamet.id
        assert data[0]['name'] == tournamet.name
        assert data[0]['sport'] == sport.id
        assert data[0]['country'] == tournamet.country

    def test_create_and_extend_tournamet_photo_gallery(self):
        sport = baker.make(Sport)
        client = APIClient()
        client.force_login(self.admin)
        activate_totp_session(client)

        with tempfile.TemporaryDirectory() as media_root:
            with self.settings(MEDIA_ROOT=media_root):
                response = client.post(
                    "/api/tournamet/",
                    {
                        "name": "Test tournament",
                        "sport": sport.id,
                        "country": "Test country",
                        "pictures": [
                            SimpleUploadedFile("first.jpg", b"first", content_type="image/jpeg"),
                            SimpleUploadedFile("second.jpg", b"second", content_type="image/jpeg"),
                        ],
                    },
                    format="multipart",
                )

                self.assertEqual(response.status_code, 201, response.content)
                tournamet_id = response.json()["id"]
                self.assertEqual(len(response.json()["photos"]), 2)
                self.assertEqual(response.json()["picture"], response.json()["photos"][0]["picture"])

                update_response = client.patch(
                    f"/api/tournamet/{tournamet_id}/",
                    {
                        "pictures": [
                            SimpleUploadedFile("third.jpg", b"third", content_type="image/jpeg"),
                        ],
                    },
                    format="multipart",
                )

                self.assertEqual(update_response.status_code, 200, update_response.content)
                self.assertEqual(len(update_response.json()["photos"]), 3)

    def test_create_list_events(self):
        sport = baker.make(Sport)
        team1 = baker.make(Team, sport=sport)
        team2 = baker.make(Team, sport=sport)
        tournamet = baker.make(Tournamet, sport=sport)
        event = baker.make(Event, tournamet=tournamet, home_team=team1, away_team=team2)

        r = self.client.get('/api/event/')
        data = r.json() 

        assert len(data) == 1
        assert data[0]['id'] == event.id
        assert data[0]['status'] == event.status
        assert data[0]['score_home'] == event.score_home
        assert data[0]['score_away'] == event.score_away
        assert data[0]['tournamet'] == tournamet.id
        assert data[0]['home_team'] == team1.id
        assert data[0]['away_team'] == team2.id

    def test_delete_sport(self):
        sports = baker.make("bets.Sport", _quantity=10)
        r = self.client.get("/api/sports/")
        data = r.json()
        assert len(data) == 10
        sport_id_to_delete = sports[3].id
        self.client.delete(f'/api/sports/{sport_id_to_delete}/')
        r = self.client.get("/api/sports/")
        data = r.json()
        assert len(data) == 9
        assert sport_id_to_delete not in [i['id'] for i in data]

    def test_delete_team(self):
        teams = baker.make("bets.Team", _quantity=10)
        r = self.client.get("/api/team/")
        data = r.json()
        assert len(data) == 10
        team_id_to_delete = teams[3].id
        self.client.delete(f'/api/team/{team_id_to_delete}/')
        r = self.client.get("/api/team/")
        data = r.json()
        assert len(data) == 9
        assert team_id_to_delete not in [i['id'] for i in data]

    def test_delete_tournamet(self):
        tournamets = baker.make("bets.Tournamet", _quantity=10)
        r = self.client.get("/api/tournamet/")
        data = r.json()
        assert len(data) == 10
        tournamet_id_to_delete = tournamets[3].id
        self.client.delete(f'/api/tournamet/{tournamet_id_to_delete}/')
        r = self.client.get("/api/tournamet/")
        data = r.json()
        assert len(data) == 9
        assert tournamet_id_to_delete not in [i['id'] for i in data]

    def test_delete_event(self):
        events = baker.make("bets.Event", _quantity=10)
        r = self.client.get("/api/event/")
        data = r.json()
        assert len(data) == 10
        event_id_to_delete = events[3].id
        self.client.delete(f'/api/event/{event_id_to_delete}/')
        r = self.client.get("/api/event/")
        data = r.json()
        assert len(data) == 9
        assert event_id_to_delete not in [i['id'] for i in data]

    def test_delete_outcome(self):
        outcomes = baker.make("bets.Outcome", _quantity=10)
        r = self.client.get("/api/outcome/")
        data = r.json()
        assert len(data) == 10
        outcome_id_to_delete = outcomes[3].id
        self.client.delete(f'/api/outcome/{outcome_id_to_delete}/')
        r = self.client.get("/api/outcome/")
        data = r.json()
        assert len(data) == 9
        assert outcome_id_to_delete not in [i['id'] for i in data]

    def test_delete_bet(self):
        bets = baker.make("bets.Bet", _quantity=10)
        r = self.client.get("/api/bets/")
        data = r.json()
        assert len(data) == 10
        bet_id_to_delete = bets[3].id
        response = self.client.delete(f'/api/bets/{bet_id_to_delete}/')
        assert response.status_code == 405
        r = self.client.get("/api/bets/")
        data = r.json()
        assert len(data) == 10
        assert bet_id_to_delete in [i['id'] for i in data]

    def test_update_sport(self):
        sports = baker.make("bets.Sport", 10)
        sport: Sport = sports[2]

        r = self.client.get(f"/api/sports/{sport.id}/")
        data = r.json()
        assert data['name'] == sport.name

        r = self.client.put(f"/api/sports/{sport.id}/", {
            "name": "Updated Sport Name", 
            "type": sport.type
        }, content_type="application/json")

        assert r.status_code == 200

        r = self.client.get(f"/api/sports/{sport.id}/")
        data = r.json()
        assert data['name'] == "Updated Sport Name"

        sport.refresh_from_db()
        assert data["name"] == sport.name

    def test_update_team(self):
        sport = baker.make(Sport)
        teams = baker.make("bets.Team", sport=sport, _quantity=10)
        team: Team = teams[2]

        r = self.client.get(f"/api/team/{team.id}/")
        data = r.json()
        assert data['name'] == team.name

        r = self.client.put(f"/api/team/{team.id}/", {
            "name": "Updated Team Name", 
            "sport": team.sport.id
        }, content_type="application/json")

        assert r.status_code == 200

        r = self.client.get(f"/api/team/{team.id}/")
        data = r.json()
        assert data['name'] == "Updated Team Name"

        team.refresh_from_db()
        assert data["name"] == team.name

    def test_update_event(self):
        sport = baker.make(Sport)
        team1 = baker.make(Team, sport=sport)
        team2 = baker.make(Team, sport=sport)
        tournamet = baker.make(Tournamet, sport=sport)
        event = baker.make(
            Event,
            tournamet=tournamet,
            home_team=team1,
            away_team=team2,
        )

        r = self.client.get(f"/api/event/{event.id}/")
        data = r.json()
        assert data['status'] == event.status

        r = self.client.put(f"/api/event/{event.id}/", {
            "status": not event.status, 
            "score_home": event.score_home,
            "score_away": event.score_away,
            "tournamet": event.tournamet.id,
            "home_team": event.home_team.id,
            "away_team": event.away_team.id
        }, content_type="application/json")

        assert r.status_code == 200

        r = self.client.get(f"/api/event/{event.id}/")
        data = r.json()
        assert data['status'] == (not event.status)

        event.refresh_from_db()
        assert data["status"] == event.status

    def test_update_outcome(self):
        sport = baker.make(Sport)
        team1 = baker.make(Team, sport=sport)
        team2 = baker.make(Team, sport=sport)
        tournamet = baker.make(Tournamet, sport=sport)
        event = baker.make(
            Event,
            tournamet=tournamet,
            home_team=team1,
            away_team=team2,
        )
        outcome = baker.make(Outcome, event=event)

        r = self.client.get(f"/api/outcome/{outcome.id}/")
        data = r.json()
        assert data['type'] == outcome.type

        r = self.client.put(f"/api/outcome/{outcome.id}/", {
            "type": "Updated Outcome Type", 
            "coef": outcome.coef + 1.0,
            "result": outcome.result,
            "status": outcome.status,
            "event": outcome.event.id
        }, content_type="application/json")

        assert r.status_code == 200

        r = self.client.get(f"/api/outcome/{outcome.id}/")
        data = r.json()
        assert data['type'] == "Updated Outcome Type"
        assert data['coef'] == (outcome.coef + 1.0)

        outcome.refresh_from_db()
        assert data["type"] == outcome.type
        assert data["coef"] == outcome.coef

    def test_update_bet(self):
        sport = baker.make(Sport)
        team1 = baker.make(Team, sport=sport)
        team2 = baker.make(Team, sport=sport)
        tournamet = baker.make(Tournamet, sport=sport)
        event = baker.make(
            Event,
            tournamet=tournamet,
            home_team=team1,
            away_team=team2,
        )
        outcome = baker.make(Outcome, event=event)
        user = baker.make(User)
        bet = baker.make(Bet, outcome=outcome, user=user)

        r = self.client.get(f"/api/bets/{bet.id}/")
        data = r.json()
        assert 'coef' in data

        self.client.force_login(user)
        activate_totp_session(self.client)
        r = self.client.put(f"/api/bets/{bet.id}/", {
            "sum": bet.sum,
            "outcome": bet.outcome.id,
            "user": bet.user.id
        }, content_type="application/json")

        assert r.status_code == 405

        r = self.client.get(f"/api/bets/{bet.id}/")
        data = r.json()
        assert 'coef' in data

        bet.refresh_from_db()
        assert Decimal(data["sum"]) == bet.sum

    def test_update_tournamet(self):
        sport = baker.make(Sport)
        tournamet = baker.make(Tournamet, sport=sport)

        r = self.client.get(f"/api/tournamet/{tournamet.id}/")
        data = r.json()
        assert data['name'] == tournamet.name

        r = self.client.put(f"/api/tournamet/{tournamet.id}/", {
            "name": "Updated Tournamet Name", 
            "sport": tournamet.sport.id,
            "country": tournamet.country
        }, content_type="application/json")

        assert r.status_code == 200

        r = self.client.get(f"/api/tournamet/{tournamet.id}/")
        data = r.json()
        assert data['name'] == "Updated Tournamet Name"

        tournamet.refresh_from_db()
        assert data["name"] == tournamet.name
