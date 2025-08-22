from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination

from .models import Review, Title
from .permissions import IsAuthorModeratorAdminOrReadOnly
from .serializers import CommentSerializer, ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """
    Обеспечивает CRUD операции для отзывов с проверкой прав доступа.
    """
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthorModeratorAdminOrReadOnly]
    pagination_class = PageNumberPagination
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_title_object(self):
        title_id = self.kwargs.get('title_id')
        return get_object_or_404(Title, id=title_id)

    def get_queryset(self):
        title_object = self.get_title_object()
        reviews_for_title = title_object.reviews.all()
        return reviews_for_title

    def perform_create(self, serializer):
        title_object = self.get_title_object()
        serializer.save(author=self.request.user, title=title_object)


class CommentViewSet(viewsets.ModelViewSet):
    """
    Обеспечивает CRUD операции для комментариев с проверкой прав доступа.
    """
    serializer_class = CommentSerializer
    permission_classes = [IsAuthorModeratorAdminOrReadOnly]
    pagination_class = PageNumberPagination
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_review_object(self):
        review_id = self.kwargs.get('review_id')
        title_id = self.kwargs.get('title_id')
        return get_object_or_404(Review, id=review_id, title_id=title_id)

    def get_queryset(self):
        review_object = self.get_review_object()
        comments_for_review = review_object.comments.all()
        return comments_for_review

    def perform_create(self, serializer):
        review_object = self.get_review_object()
        serializer.save(author=self.request.user, review=review_object)
