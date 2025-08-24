from rest_framework import serializers
from rest_framework.relations import SlugRelatedField
from reviews.constants import REVIEW_SCORE_MAX, REVIEW_SCORE_MIN
from reviews.models import Category, Genre, Review, Title


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для модели Категорий."""
    class Meta:
        model = Category
        exclude = ('id',)


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Жанров."""
    class Meta:
        model = Genre
        exclude = ('id',)


class TitleReadSerializer(serializers.ModelSerializer):
    """Сериализатор для чтения (GET) произведений."""
    category = CategorySerializer(read_only=True)
    genre = GenreSerializer(many=True, read_only=True)
    rating = serializers.IntegerField(read_only=True)

    class Meta:
        model = Title
        fields = (
            'id', 'name', 'year', 'rating', 'description', 'genre', 'category'
        )


class TitleWriteSerializer(serializers.ModelSerializer):
    """Сериализатор для записи (POST, PATCH) произведений."""
    category = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Category.objects.all()
    )
    genre = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Genre.objects.all(),
        many=True
    )

    class Meta:
        model = Title
        # Выводим все поля модели
        fields = ('id', 'name', 'year', 'description', 'genre', 'category')


class ReviewSerializer(serializers.ModelSerializer):
    """
    Обрабатывает создание и валидацию отзывов на произведения.
    """
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')
        extra_kwargs = {
            'score': {
                'min_value': REVIEW_SCORE_MIN,
                'max_value': REVIEW_SCORE_MAX,
                'error_messages': {
                    'min_value': (
                        f'Оценка не может быть меньше {REVIEW_SCORE_MIN}.'
                    ),
                    'max_value': (
                        f'Оценка не может быть больше {REVIEW_SCORE_MAX}.'
                    )
                }
            }
        }

    def validate(self, data):
        request = self.context['request']
        # Пропускаем валидацию для анонимных пользователей
        if not request.user.is_authenticated:
            return data

        if request.method == 'POST':
            author = request.user
            title_id = self.context['view'].kwargs.get('title_id')
            if author.reviews.filter(
                    author=author, title_id=title_id).exists():
                raise serializers.ValidationError(
                    'Вы уже оставили отзыв на это произведение.'
                )
        return data
