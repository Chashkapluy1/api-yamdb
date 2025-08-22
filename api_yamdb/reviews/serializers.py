from django.core.validators import ValidationError
from rest_framework import serializers
from rest_framework.relations import SlugRelatedField

from .models import Comment, Review, Title


class ReviewSerializer(serializers.ModelSerializer):
    """
    Обрабатывает создание и валидацию отзывов на произведения.
    Проверяет уникальность отзыва пользователя на одно произведение.
    """
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate(self, data):
        request = self.context['request']

        if request.method != 'POST':
            return data

        # Проверка аутентификации
        if not request.user.is_authenticated:
            raise serializers.ValidationError('Требуется авторизация')

        title_id = self.context['view'].kwargs.get('title_id')

        # Проверка существования произведения
        from .models import Title
        if not Title.objects.filter(id=title_id).exists():
            raise serializers.ValidationError('Произведение не найдено')

        # Проверка уникальности отзыва
        if Review.objects.filter(
            title_id=title_id, author=request.user
        ).exists():
            raise serializers.ValidationError(
                'Вы уже оставили отзыв на это произведение'
            )

        return data


class CommentSerializer(serializers.ModelSerializer):
    """
    Обрабатывает создание и отображение комментариев к отзывам.
    """
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
