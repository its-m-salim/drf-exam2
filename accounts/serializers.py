
from rest_framework import serializers
from .models import User
from django.contrib.auth import authenticate

class RegisterSerializer(serializers.Serializer):

    username = serializers.CharField(max_length = 150)
    password = serializers.CharField(write_only = True)
    email = serializers.EmailField()
    def validate_username(self, value):
        if User.objects.filter(username = value).exists():
            raise serializers.ValidationError(
                "User with this username alredy exists"
            )

        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('User with this email already exists')
        return value


    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only = True)


    def validate(self, attrs):
        user = authenticate(**attrs)
        if not user:
            raise serializers.ValidationError(
                "wrong password or login"
            )

        attrs['user'] = user
        return attrs
    

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']
