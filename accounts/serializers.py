from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from accounts.models import User


class SignupSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True, required=True)

    class Meta:

        model = User

        fields = (
            "email",
            "password",
            "first_name",
            "last_name",
        )


    def validate_email(self, value):

        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")

        return value


    def validate_password(self, value):

        validate_password(value)

        return value


    def create(self, validated_data):

        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        return user
