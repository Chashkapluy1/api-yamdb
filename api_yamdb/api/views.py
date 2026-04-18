from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from rest_framework import filters, mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import AccessToken

from reviews.models import Category, Genre, Title
from .filters import TitleFilter
from .permissions import (IsAdmin, IsAdminOrReadOnly,
                          IsAuthorModeratorAdminOrReadOnly)
from .serializers import (CategorySerializer, GenreSerializer,
                          ReviewSerializer, SignUpSerializer,
                          TitleReadSerializer, TitleWriteSerializer,
                          TokenSerializer, UserProfileSerializer,
                          UserSerializer)

User = get_user_model()


class ListCreateDestroyViewSet(mixins.ListModelMixin,
                               mixins.CreateModelMixin,
                               mixins.DestroyModelMixin,
                               viewsets.GenericViewSet):
    """Базовый вьюсет для списков, создания и удаления."""
    pass


class CategoryViewSet(ListCreateDestroyViewSet):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name',)
    pagination_class = PageNumberPagination
    lookup_field = 'slug'


class GenreViewSet(ListCreateDestroyViewSet):
    queryset = Genre.objects.all().order_by('name')
    serializer_class = GenreSerializer
    permission_classes = (IsAdminOrReadOnly,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('name',)
    pagination_class = PageNumberPagination
    lookup_field = 'slug'


class TitleViewSet(viewsets.ModelViewSet):
    # Добавил annotate для подсчета рейтинга
    queryset = Title.objects.annotate(
        rating=Avg('reviews__score')
    ).order_by('name')
    permission_classes = (IsAdminOrReadOnly,)
    pagination_class = PageNumberPagination
    filterset_class = TitleFilter
    search_fields = ('name', 'category__slug', 'genre__slug')
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return TitleReadSerializer
        return TitleWriteSerializer


class SignUpView(APIView):
    """
    Вью для регистрации пользователя.
    Принимает POST-запрос с 'email' и 'username'.
    """
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_instance, _ = User.objects.get_or_create(
            **serializer.validated_data
        )

        confirmation_code = default_token_generator.make_token(user_instance)

        try:
            send_mail(
                subject='Код подтверждения для YaMDb',
                message=(
                    f'Привет, {user_instance.username}!\n\n'
                    f'Вот ваш код подтверждения: {confirmation_code}\n\n'
                    f'Ваши разрабы'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user_instance.email],
                fail_silently=False,
            )
        except Exception:
            return Response(
                {'error': 'Ошибка отправки email.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(serializer.data, status=status.HTTP_200_OK)


class TokenView(APIView):
    """
    Вью для получения JWT-токена.
    Принимает POST-запрос с 'username' и 'confirmation_code'.
    """
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data['username']
        confirmation_code = serializer.validated_data['confirmation_code']

        user_object = get_object_or_404(User, username=username)

        if not default_token_generator.check_token(user_object,
                                                   confirmation_code):
            error_response = {
                'confirmation_code': 'Неверный код подтверждения.'
            }
            return Response(error_response, status=status.HTTP_400_BAD_REQUEST)

        token = AccessToken.for_user(user_object)
        return Response({'token': str(token)}, status=status.HTTP_200_OK)


class UserViewSet(viewsets.ModelViewSet):
    """
    Вьюсет для управления пользователями.
    Доступен только администратору.
    """
    queryset = User.objects.all().order_by('id')
    serializer_class = UserSerializer
    permission_classes = (IsAdmin,)
    lookup_field = 'username'
    filter_backends = (filters.SearchFilter,)
    search_fields = ('username',)
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    @action(
        detail=False,
        methods=['get', 'patch'],
        permission_classes=(IsAuthenticated,),
        url_path='me'
    )
    def user_profile(self, request):
        """
        Эндпоинт /users/me/ для получения и редактирования
        своего профиля.
        """
        current_user = request.user
        if request.method == 'GET':
            serializer = UserProfileSerializer(current_user)
            return Response(serializer.data)

        if request.method == 'PATCH':
            serializer = UserProfileSerializer(
                current_user, data=request.data, partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)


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
        return title_object.reviews.all()

    def perform_create(self, serializer):
        title_object = self.get_title_object()
        serializer.save(author=self.request.user, title=title_object)
