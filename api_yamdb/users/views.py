from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from django.conf import settings
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import AccessToken

from .permissions import IsAdmin
from .serializers import (SignUpSerializer, TokenSerializer,
                          UserProfileSerializer,
                          UserSerializer)

User = get_user_model()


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
        except Exception as e:
            print(f"Ошибка отправки email: {e}")
            return Response(
                {'error': 'Не удалось отправить код подтверждения.'},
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
