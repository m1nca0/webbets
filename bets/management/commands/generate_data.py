from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker
import random

from bets.models import Sport, Tournamet, Team, Event, Outcome, Bet, Profile


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker('ru_RU')

        # Виды спорта — 20 записей
        for _ in range(20):
            Sport.objects.create(
                name=fake.word().capitalize(),
                type=random.choice(['team', 'individual', 'pair'])
            )

        # Турниры — 20 записей
        sports = list(Sport.objects.all())
        for _ in range(20):
            Tournamet.objects.create(
                name=f'{fake.city()} турнир',
                sport=random.choice(sports),
                country=fake.country()
            )

        # События — 20 записей (команды берём из существующих, т.к. у Team есть картинка)
        teams = list(Team.objects.all())
        tournamets = list(Tournamet.objects.all())
        for _ in range(20):
            home = random.choice(teams)
            away = random.choice(teams)
            while away == home and len(teams) > 1:
                away = random.choice(teams)
            Event.objects.create(
                status=random.choice([True, False]),
                score_home=random.randint(0, 6),
                score_away=random.randint(0, 6),
                tournamet=random.choice(tournamets),
                home_team=home,
                away_team=away
            )

        # Исходы — 20 записей
        events = list(Event.objects.all())
        for _ in range(20):
            Outcome.objects.create(
                type=random.choice(['Победа 1', 'Ничья', 'Победа 2']),
                coef=round(random.uniform(1.1, 5.0), 2),
                result=random.choice([True, False, None]),
                status=random.choice([True, False]),
                event=random.choice(events)
            )

        # Ставки — 20 записей
        outcomes = list(Outcome.objects.all())
        users = list(User.objects.all())
        for _ in range(20):
            Bet.objects.create(
                sum=round(random.uniform(10, 1000), 2),
                outcome=random.choice(outcomes),
                user=random.choice(users)
            )

        # Пользователи (профили создадутся автоматически через сигнал) — 20 записей
        for _ in range(20):
            username = fake.user_name()
            User.objects.create_user(
                username=username,
                email=fake.email(),
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                password='123'
            )

        self.stdout.write(self.style.SUCCESS('Данные добавлены (по 20 записи для каждой модели, кроме моделей с картинками)'))