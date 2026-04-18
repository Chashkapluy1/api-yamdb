from rest_framework import serializers
from rest_framework.relations import SlugRelatedField

from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    """
    Обрабатывает создание и отображение комментариев к отзывам.
    """
    author = SlugRelatedField(slug_field='username', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'text', 'author', 'pub_date')
