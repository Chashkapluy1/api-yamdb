from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
import random

User = get_user_model()


class SignUpSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True, max_length=254)
    username = serializers.CharField(required=True, max_length=150)

    def validate_email(self, value):
        try:
            validate_email(value)
        except ValidationError:
            raise serializers.ValidationError('Некорректный email адрес')
        return value

    def validate(self, data):
        email = data.get('email')
        username = data.get('username')

        if User.objects.filter(
            email=email
        ).exclude(username=username).exists():
            raise serializers.ValidationError({
                'email': 'Email уже используется другим пользователем!'
            })

        if User.objects.filter(
            username=username
        ).exclude(email=email).exists():
            raise serializers.ValidationError({
                'username': 'Username уже занят другим пользователем!'
            })

        return data

    def create(self, validated_data):

        email = validated_data['email']
        username = validated_data['username']

        user, created = User.objects.get_or_create(
            username=username,
            email=email,
        )

        user.confirmation_code = str(random.randint(100000, 999999))
        user.save()
        print(f'Код подтверждения для {user.email}: {user.confirmation_code}')

        return user
