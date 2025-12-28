from rest_framework import serializers
from accounts.models import *
from django.core.mail import send_mail
from django.contrib.auth.hashers import make_password
import random

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.IntegerField()

    class Meta:
        model = CustomUser
        fields = ["email", "password", "full_name", "role","phone_number","address"]

    def validate_role(self, value):
        if value not in [2, 3]:
            raise serializers.ValidationError("Invalid role")
        return value

    def create(self, validated_data):
        return CustomUser.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            role=validated_data["role"],
            full_name=validated_data.get("full_name"),
            phone_number=validated_data.get("phone_number"),
            address=validated_data.get("address")
            
        )

class RequestOtpSerializer(serializers.Serializer):
    email = serializers.CharField()

    def validate(self, data):
        email = data.get("email")
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError({"email": "User not found"})

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        PasswordResetOtp.objects.create(user=user, otp=otp)

        # Send OTP
        send_mail(
            subject="Your Password Reset OTP",
            message=f"Hello {user.email}, your OTP for password reset is {otp}. It is valid for 2 minutes.",
            from_email="athulkp129@gmail.com",
            recipient_list=[user.email],
            fail_silently=False,
        )
        print(f"OTP for {user.email} is: {otp}")  # Debug only

        data["user"] = user
        return data

class ResendOtpSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate(self, data):
        email = data.get("email")

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError({"email": "User not found"})

        otp_instance = PasswordResetOtp.objects.filter(
            user=user, is_verified=False
        ).order_by("-created_at").first()

        if otp_instance and not otp_instance.is_expired():
            otp = otp_instance.otp
        else:
            if otp_instance:
                otp_instance.delete()
            otp = str(random.randint(100000, 999999))
            PasswordResetOtp.objects.create(user=user, otp=otp)

        send_mail(
            subject="Your Password Reset OTP",
            message=f"Your OTP for password reset is {otp}. It is valid for 2 minutes.",
            from_email="athulkp129@gmail.com",
            recipient_list=[user.email],
            fail_silently=False,
        )

        return data


class VerifyOtpSerializer(serializers.Serializer):
    email = serializers.CharField()
    otp = serializers.CharField()

    def validate(self, data):
        email = data.get("email")
        otp = data.get("otp")
        try:
            user = CustomUser.objects.get(email=email)
            otp_instance = PasswordResetOtp.objects.filter(
                user=user, otp=otp
            ).latest("created_at")

            if otp_instance.is_expired():
                raise serializers.ValidationError({"otp": "OTP expired"})

            otp_instance.is_verified = True
            otp_instance.save()
            data["user"] = user
        except (CustomUser.DoesNotExist, PasswordResetOtp.DoesNotExist):
            raise serializers.ValidationError({"otp": "Invalid email or OTP"})

        return data



class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.CharField()
    new_password = serializers.CharField()

    def validate(self, data):
        email = data.get("email")
        new_password = data.get("new_password")
        try:
            user = CustomUser.objects.get(email=email)
            otp_instance = PasswordResetOtp.objects.filter(
                user=user).latest("created_at")

            if not otp_instance.is_verified:
                raise serializers.ValidationError({"otp": "OTP not verified"})

            # Reset password
            user.set_password(new_password)
            user.save()

            otp_instance.delete()
            data["user"] = user
        except (CustomUser.DoesNotExist, PasswordResetOtp.DoesNotExist):
            raise serializers.ValidationError(
                {"email": "User not found or no OTP record"})

        return data
    
class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True)
    confirm_password = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        user = self.context['request'].user

        if not user.check_password(data['old_password']):
            raise serializers.ValidationError(
                {"old_password": "Old password is incorrect."})

        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError(
                {"confirm_password": "New passwords do not match."})

        return data

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user  