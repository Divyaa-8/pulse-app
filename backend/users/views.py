from django.contrib.auth import get_user_model
from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .models import Follow
from .serializers import (
    UserPublicSerializer, RegisterSerializer, UserUpdateSerializer
)

User = get_user_model()


class RegisterView(APIView):
    """POST /api/users/register/  — create a new account."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user': UserPublicSerializer(user, context={'request': request}).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """POST /api/users/login/  — returns auth token."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        from django.contrib.auth import authenticate
        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserPublicSerializer(user, context={'request': request}).data
        })


class LogoutView(APIView):
    """POST /api/users/logout/  — invalidate token."""

    def post(self, request):
        request.user.auth_token.delete()
        return Response({'message': 'Logged out successfully.'})


class ProfileView(APIView):
    """
    GET  /api/users/profile/<username>/  — view any profile
    PATCH /api/users/profile/me/         — edit your own profile
    """
    def get_permissions(self):
        if self.request.method == 'PATCH':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get(self, request, username):
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=404)
        serializer = UserPublicSerializer(user, context={'request': request})
        return Response(serializer.data)

    def patch(self, request, username=None):
        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                UserPublicSerializer(request.user, context={'request': request}).data
            )
        return Response(serializer.errors, status=400)


class MeView(APIView):
    """GET /api/users/me/  — get the logged-in user's profile."""

    def get(self, request):
        serializer = UserPublicSerializer(request.user, context={'request': request})
        return Response(serializer.data)


class FollowView(APIView):
    """
    POST   /api/users/<username>/follow/   — follow a user
    DELETE /api/users/<username>/follow/   — unfollow a user
    """

    def post(self, request, username):
        try:
            target = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=404)

        if target == request.user:
            return Response({'error': "You can't follow yourself."}, status=400)

        follow, created = Follow.objects.get_or_create(
            follower=request.user, followee=target
        )
        if not created:
            return Response({'message': 'Already following.'})
        return Response({'message': f'You are now following {target.username}.'})

    def delete(self, request, username):
        try:
            target = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=404)

        Follow.objects.filter(follower=request.user, followee=target).delete()
        return Response({'message': f'Unfollowed {target.username}.'})


class UserListView(generics.ListAPIView):
    """GET /api/users/  — search users by username."""
    serializer_class = UserPublicSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        q = self.request.query_params.get('search', '')
        return User.objects.filter(username__icontains=q)[:20]
