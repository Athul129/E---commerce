from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializer import *
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate

class RegisterView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "Success": True,
                "message": "Registration successful",
                "data": serializer.data,
                "errors": None
            }, status=status.HTTP_201_CREATED)

        return Response({
            "Success": False,
            "message": "Registration failed",
            "data": None,
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
class UserLoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        user = authenticate(request, email=email, password=password)

        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                "success": True,
                "message": "Login successful",
                "data": {
                    "email": user.email,
                    "full_name": user.full_name,
                    "role": user.role,
                    "access": str(refresh.access_token),
                    "refresh": str(refresh)
                },
                "errors": None
            }, status=status.HTTP_200_OK)
        return Response({
            "success": False,
            "message": "Invalid credentials",
            "errors": None
        }, status=status.HTTP_401_UNAUTHORIZED)    

class RequestOtpView(APIView):
    def post(self, request):
        serializer = RequestOtpSerializer(data=request.data)
        if serializer.is_valid():
            return Response({
                "Success": True,
                "message": "OTP sent to email",
                "data": None,
                "errors": None
            })
        return Response({
            "Success": False,
            "message": "Validation failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)

class ResendOtpView(APIView):
    def post(self, request):
        serializer = ResendOtpSerializer(data=request.data)

        if serializer.is_valid():
            return Response({
                "Success": True,
                "message": "OTP resent successfully",
                "data": None,
                "errors": None
            })

        return Response({
            "Success": False,
            "message": "Validation failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)


class VerifyOtpView(APIView):
    def post(self, request):
        serializer = VerifyOtpSerializer(data=request.data)
        if serializer.is_valid():
            return Response({
                "Success": True,
                "message": "OTP verified",
                "data": None,
                "errors": None
            })
        return Response({
            "Success": False,
            "message": "Validation failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)


class ResetPasswordView(APIView):
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            return Response({
                "Success": True,
                "message": "Password reset successful",
                "data": None,
                "errors": None
            })
        return Response({
            "Success": False,
            "message": "Validation failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)

class ChangePasswordView(APIView):
    authentication_classes = [JWTAuthentication] 
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data, context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            Response_data = {
                "Success": True,
                "message": "Password changed successfully.",
                "data": None,
                "errors": None
            }
            return Response(Response_data, status=status.HTTP_200_OK)

        Response_data = {
            "Success": False,
            "message": "Password change failed.",
            "data": None,
            "errors": serializer.errors
        }
        return Response(Response_data, status=status.HTTP_400_BAD_REQUEST)