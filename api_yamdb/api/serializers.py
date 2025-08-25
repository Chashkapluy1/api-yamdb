from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from rest_framework import serializers

from rest_framework.relations import SlugRelatedField
from reviews.constants import REVIEW_SCORE_MAX, REVIEW_SCORE_MIN
from reviews.models import Category, Genre, Review, Title


User = get_user_model()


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


class SignUpSerializer(serializers.Serializer):
    """Сериализатор для регистрации нового пользователя."""
    username = serializers.CharField(
        max_length=150,
        validators=[
            RegexValidator(
                regex=r'^[\w.@+-]+\Z',
                message='Имя пользователя содержит недопустимые символы.'
            )
        ]
    )
    email = serializers.EmailField(max_length=254)

    def validate_username(self, value):
        if value.lower() == 'me':
            raise serializers.ValidationError(
                "Имя пользователя 'me' запрещено."
            )
        return value

    def validate(self, data):
        """
        Проверяет, что username и email не заняты другими пользователями.
        """
        username = data.get('username')
        email = data.get('email')

        if User.objects.filter(username=username, email=email).exists():
            return data

        if User.objects.filter(username=username).exists():
            raise serializers.ValidationError(
                {'username': 'Пользователь с таким именем уже существует.'}
            )

        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                {'email': 'Пользователь с таким email уже существует.'}
            )

        return data


class TokenSerializer(serializers.Serializer):
    """Сериализатор для получения JWT-токена."""
    username = serializers.CharField(max_length=150, required=True)
    confirmation_code = serializers.CharField(required=True)


class UserSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели User.
    Используется администратором для управления пользователями.
    """
    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name',
            'last_name', 'bio', 'role'
        )


class UserProfileSerializer(UserSerializer):
    """
    Сериализатор для профиля пользователя (/users/me/).
    Поле 'role' сделано только для чтения.
    """
    class Meta(UserSerializer.Meta):
        read_only_fields = ('role',)

        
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
