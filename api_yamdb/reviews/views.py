from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination

from .models import Review
from .permissions import IsAuthorModeratorAdminOrReadOnly
from .serializers import CommentSerializer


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
        return review_object.comments.all()

    def perform_create(self, serializer):
        review_object = self.get_review_object()
        serializer.save(author=self.request.user, review=review_object)
