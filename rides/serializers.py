from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Ride, RideRequest, Rating
from django.utils import timezone

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name', 'phone_number', 'role', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            full_name=validated_data['full_name'],
            phone_number=validated_data['phone_number'],
            role=validated_data['role'],
            password=validated_data['password']
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'full_name', 'phone_number', 'role', 'verified']


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        from django.contrib.auth import authenticate
        user = authenticate(username=data['username'], password=data['password'])
        if user is None:
            raise serializers.ValidationError("Invalid credentials.")
        if not user.is_active:
            raise serializers.ValidationError("Account is inactive.")
        return user



class RideSerializer(serializers.ModelSerializer):
    driver = serializers.ReadOnlyField(source='driver.username')

    class Meta:
        model = Ride
        fields = ['id', 'driver', 'origin', 'destination', 'departure_time', 'available_seats', 'cost', 'notes', 'created_at']


class RideRequestSerializer(serializers.ModelSerializer):
    rider = serializers.ReadOnlyField(source='rider.username')
    ride_details = RideSerializer(source='ride', read_only=True)

    class Meta:
        model = RideRequest
        fields = ['id', 'ride', 'ride_details', 'rider', 'status', 'created_at']



class RatingSerializer(serializers.ModelSerializer):
    rater = serializers.ReadOnlyField(source='rater.username')
    rated_user = serializers.ReadOnlyField(source='rated_user.username')

    class Meta:
        model = Rating
        fields = ['id', 'ride', 'rater', 'rated_user', 'score', 'comment', 'created_at']
