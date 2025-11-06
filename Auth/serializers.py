from rest_framework import serializers
from .models import CustomUser, Event
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['email', 'first_name', 'last_name', 'password']

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        return value
        
    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email is already in use.")       
        return value
        
    def create(self, validated_data):
        # Use the manager’s create_user() method, which hashes password
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user

# User SignIn token serializer to be implemented

class CustomTokenSerializer(TokenObtainPairSerializer):

    username_field = 'email'

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        print("user in serializer", user)
        token['email'] = user.email
        return token
    


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ['id', 'name', 'date', 'location', 'description', 'created_date', 'created_by', 'is_active', 'image']
        read_only_fields = ['id', 'created_date', 'created_by']

    def validate_date(self, value):
        from datetime import date
        if value < date.today():
            raise serializers.ValidationError("Event date cannot be in the past.")
        return value


    