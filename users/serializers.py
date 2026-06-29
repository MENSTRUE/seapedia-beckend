from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserRole, RoleChoices

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    roles = serializers.ListField(
        child=serializers.ChoiceField(choices=RoleChoices.choices),
        write_only=True
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'first_name', 'last_name', 'roles')

    def validate_roles(self, roles):
        if 'ADMIN' in roles:
            raise serializers.ValidationError("Cannot register as Admin.")
        if not roles:
            raise serializers.ValidationError("At least one role required.")
        return roles

    def create(self, validated_data):
        roles = validated_data.pop('roles')
        user = User.objects.create_user(**validated_data)
        for role in roles:
            UserRole.objects.create(user=user, role=role)
        # auto create wallet if BUYER
        if 'BUYER' in roles:
            from wallet.models import Wallet
            Wallet.objects.get_or_create(buyer=user)
        return user

class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRole
        fields = ('role',)

class UserProfileSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'roles')

    def get_roles(self, obj):
        return list(obj.roles.values_list('role', flat=True))
