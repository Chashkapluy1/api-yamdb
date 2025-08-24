import csv
import os

from django.conf import settings
from django.core.management.base import BaseCommand
from reviews.models import Category, Comment, Genre, Review, Title
from users.models import User


class Command(BaseCommand):
    help = 'Загрузка данных из CSV файлов в базу данных'

    def handle(self, *args, **kwargs):
        DATA_MAP = {
            User: 'users.csv',
            Category: 'category.csv',
            Genre: 'genre.csv',
            Title: 'titles.csv',
            Review: 'review.csv',
            Comment: 'comments.csv',
        }

        for model, filename in DATA_MAP.items():
            file_path = os.path.join(
                settings.BASE_DIR, 'static', 'data', filename
            )
            try:
                with open(file_path, 'r', encoding='utf-8') as csv_file:
                    reader = csv.DictReader(csv_file)
                    for row in reader:
                        if 'category' in row:
                            row['category'] = Category.objects.get(
                                id=row['category']
                            )
                        if 'author' in row:
                            row['author'] = User.objects.get(id=row['author'])
                        model.objects.get_or_create(**row)
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Загружены данные для {model.__name__}')
                )
            except FileNotFoundError:
                self.stdout.write(
                    self.style.ERROR(f'Файл {filename} не найден.')
                )

        m2m_file_path = os.path.join(
            settings.BASE_DIR, 'static', 'data', 'genre_title.csv'
        )
        try:
            with open(m2m_file_path, 'r', encoding='utf-8') as csv_file:
                reader = csv.DictReader(csv_file)
                for row in reader:
                    title = Title.objects.get(id=row['title_id'])
                    genre = Genre.objects.get(id=row['genre_id'])
                    title.genre.add(genre)
            self.stdout.write(
                self.style.SUCCESS('Связи Genre-Title установлены')
            )
        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR('Файл genre_title.csv не найден.')
            )
