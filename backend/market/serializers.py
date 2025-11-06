from __future__ import annotations

from typing import Any

from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers

from .models import FarmerProfile, Product


class FarmerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FarmerProfile
        fields = ['id', 'name', 'location', 'contact_number']


class UserSerializer(serializers.ModelSerializer):
    farmer_profile = FarmerProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'farmer_profile']


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    name = serializers.CharField(max_length=255)
    location = serializers.CharField(max_length=255)
    contact_number = serializers.CharField(max_length=50)

    def validate_username(self, value: str) -> str:
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('Username is already taken')
        return value

    def validate_email(self, value: str) -> str:
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('Email is already in use')
        return value

    @transaction.atomic
    def create(self, validated_data: dict[str, Any]) -> User:
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )
        FarmerProfile.objects.create(
            user=user,
            name=validated_data['name'],
            location=validated_data['location'],
            contact_number=validated_data['contact_number'],
        )
        return user


class ProductSerializer(serializers.ModelSerializer):
    farmer = FarmerProfileSerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'farmer', 'product_name', 'price', 'quantity', 'description',
            'photo_url', 'location', 'mode_of_payment', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'farmer', 'created_at', 'updated_at']

    def create(self, validated_data: dict[str, Any]) -> Product:
        request = self.context.get('request')
        farmer_profile = getattr(request.user, 'farmer_profile', None)
        if farmer_profile is None:
            raise serializers.ValidationError('User must be a farmer to create products')
        return Product.objects.create(farmer=farmer_profile, **validated_data)

    def update(self, instance: Product, validated_data: dict[str, Any]) -> Product:
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


