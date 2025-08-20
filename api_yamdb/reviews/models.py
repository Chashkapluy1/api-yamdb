from django.db import models


#from users.models import User

# --- Модели Тимлида ---


class Category(models.Model):
    """Модель для категорий произведений (Фильмы, Книги, Музыка)."""
    name = models.CharField(
        'Название категории',
        max_length=256
    )
    slug = models.SlugField(
        'Идентификатор (slug)',
        max_length=50,
        unique=True  # slug должен быть уникальным
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Genre(models.Model):
    """Модель для жанров произведений."""
    name = models.CharField(
        'Название жанра',
        max_length=256
    )
    slug = models.SlugField(
        'Идентификатор (slug)',
        max_length=50,
        unique=True
    )

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'

    def __str__(self):
        return self.name


class Title(models.Model):
    """Модель для произведений."""
    name = models.CharField('Название произведения', max_length=256)
    year = models.IntegerField('Год выпуска')
    description = models.TextField('Описание', blank=True, null=True)

    # Связь с моделью Жанр
    genre = models.ManyToManyField(
        Genre,
        through='GenreTitle',  # Промежуточная модель для связи
        verbose_name='Жанр'
    )

    # Связь с моделью Категория (один-ко-многим)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,  # При удалении категории, поле в произведениях станет NULL
        related_name='titles',
        blank=True,
        null=True,
        verbose_name='Категория'
    )

    class Meta:
        verbose_name = 'Произведение'
        verbose_name_plural = 'Произведения'

    def __str__(self):
        return self.name


class GenreTitle(models.Model):
    """Промежуточная модель для связи Genre и Title."""
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    title = models.ForeignKey(Title, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.title} - {self.genre}'
