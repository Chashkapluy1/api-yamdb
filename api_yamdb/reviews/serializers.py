from rest_framework import serializers
from rest_framework.relations import SlugRelatedField

from .models import Comment, Review


class ReviewSerializer(serializers.ModelSerializer):
    """
    Обрабатывает создание и валидацию отзывов на произведения.
    """
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate(self, data):
        request = self.context['request']
        # Пропускаем валидацию для анонимных пользователей
        if not request.user.is_authenticated:
            return data

        if request.method == 'POST':
            author = request.user
            title_id = self.context['view'].kwargs.get('title_id')
            if Review.objects.filter(
                    author=author, title_id=title_id).exists():
                raise serializers.ValidationError(
                    'Вы уже оставили отзыв на это произведение.'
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
