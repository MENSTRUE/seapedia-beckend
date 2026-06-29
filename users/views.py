from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from django.contrib.auth import authenticate
from .serializers import RegisterSerializer, UserProfileSerializer
from .models import UserRole, RoleChoices

class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        roles = list(user.roles.values_list('role', flat=True))
        return Response({
            'user': UserProfileSerializer(user).data,
            'roles': roles,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            return Response({'error': 'Invalid credentials'}, status=400)
        refresh = RefreshToken.for_user(user)
        roles = list(user.roles.values_list('role', flat=True))
        return Response({
            'user': UserProfileSerializer(user).data,
            'roles': roles,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logged out successfully'})
        except Exception:
            return Response({'error': 'Invalid token'}, status=400)

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)

class AddRoleView(APIView):
    """Allow user to add a role to their account"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        role = request.data.get('role')
        if role not in [r[0] for r in RoleChoices.choices] or role == 'ADMIN':
            return Response({'error': 'Invalid role'}, status=400)
        _, created = UserRole.objects.get_or_create(user=request.user, role=role)
        if role == 'BUYER':
            from wallet.models import Wallet
            Wallet.objects.get_or_create(buyer=request.user)
        return Response({'message': f'Role {role} added', 'created': created})
