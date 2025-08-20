from rest_framework import serializers
from reviews.models import Category, Genre, Title


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для модели Категорий."""
    class Meta:
        model = Category
        fields = ('name', 'slug') # Указываем, какие поля выводить


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Жанров."""
    class Meta:
        model = Genre
        fields = ('name', 'slug')


class TitleSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Произведений."""
    # Вместо id выводим slug-и для связанных полей, как требует документация
    category = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Category.objects.all()
    )
    genre = serializers.SlugRelatedField(
        slug_field='slug',
        queryset=Genre.objects.all(),
        many=True # Указываем, что жанров может быть много
    )

    class Meta:
        model = Title
        # Выводим все поля модели
        fields = '__all__'
