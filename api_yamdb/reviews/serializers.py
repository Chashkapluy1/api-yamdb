from rest_framework import serializers
from rest_framework.relations import SlugRelatedField
from django.core.validators import ValidationError

from .models import Review, Comment


class ReviewSerializer(serializers.ModelSerializer):
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'text', 'author', 'score', 'pub_date')

    def validate(self, data):
        if self.context['request'].method != 'POST':
            return data

        title_id = self.context['view'].kwargs.get('title_id')
        user = self.context['request'].user

        if Review.objects.filter(title_id=title_id, author=user).exists():
            raise ValidationError('Вы уже оставили отзыв на это произведение')

        return data

    def validate_score(self, value):
        if not 1 <= value <= 10:
            raise ValidationError('Оценка должна быть от 1 до 10')
        return value


class CommentSerializer(serializers.ModelSerializer):
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
