import csv
from django.core.management.base import BaseCommand
from reviews.models import Category, Genre, Title, GenreTitle
#from users.models import User


class Command(BaseCommand):
    help = 'Загрузка данных из CSV файлов'

    def handle(self, *args, **kwargs):
        files_to_models = {
            'category.csv': (Category, ['id', 'name', 'slug']),
            'genre.csv': (Genre, ['id', 'name', 'slug']),
            'users.csv': (User, ['id', 'username', 'email', 'role', 'bio', 'first_name', 'last_name']),
            'titles.csv': (Title, ['id', 'name', 'year', 'category_id']),
        }

        for filename, (model, fields) in files_to_models.items():
            with open(f'static/data/{filename}', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    model.objects.get_or_create(**row)

        # Отдельно обрабатываем связи many-to-many
        with open('static/data/genre_title.csv', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                GenreTitle.objects.get_or_create(**row)

        self.stdout.write(self.style.SUCCESS('Данные успешно загружены.'))
