from django.shortcuts import render
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework.views import APIView
from .serializers import *
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.permissions import IsAuthenticated


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer




class LoginView(APIView):

    def post(self, request):

        serializer = LoginSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        print(user)
        refresh = RefreshToken().for_user(user)

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh)
            },status=status.HTTP_200_OK
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):

        refresh = request.data.get('refresh')

        if not refresh:
            return Response(
                {'error': "refresh token required"}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            token = RefreshToken(refresh)

            if token.payload['user_id'] != request.user.id:
                return Response({'its not your token!'}, status=status.HTTP_403_FORBIDDEN)

            token.blacklist()

            return Response({'message': "logout success"}, status=status.HTTP_200_OK)

        except TokenError:
            return Response({'error': "invalid or expired token"}, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user


class RefreshView(APIView):
    def post(self, request):
        serializer = TokenRefreshSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            serializer.validated_data, 
            status=status.HTTP_200_OK
        )

