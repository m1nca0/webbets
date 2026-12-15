from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from transliterate import translit

from faker import Faker
import random
import re
from tqdm import tqdm

from marks.models import Group, Profile


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker('ru_RU')

        word = 'ИСТБАУЭВ'


        group_titles = set()
        for _ in range(40):
            for _ in range(10):
                title = ''.join(random.choices(word, k=3)) + 'б'
                if title not in group_titles:
                    group_titles.add(title)
                    break

        groups = []
        for g in group_titles:
            for n in range(2):
                groups.append(Group.objects.create(
                    title=g,
                    number=n+1,
                    year=random.randint(2024,2026)
                ))

        for _ in tqdm(list(range(1000))):
            fio = fake.name()
            fio_translited = translit(fio,  'ru', reversed=True).lower()
            fio_translited = re.sub("['-]", "", fio_translited)
            fio_translited = fio_translited.replace(" ", "_")
            
            username = f"student_{fio_translited}"

            splitted_name = fio.split(" ")
            if len(splitted_name) != 3:
                continue
            first_name, last_name, _ = fio.split(" ")
            
            user = User.objects.create_user(
                username=username,
                email=f"{username}@yandex.ru",
                first_name=first_name,
                last_name=last_name,
                password="123"
            )

            user.profile.group = random.choice(groups)
            user.profile.role = Profile.Role.student
            user.profile.save()