from django.urls import path
from .views import *

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', UserLoginView.as_view()),
    path("forgot-password/", RequestOtpView.as_view()),
    path("verify-otp/", VerifyOtpView.as_view()),
    path("reset-password/", ResetPasswordView.as_view()),
    path("resend-otp/", ResendOtpView.as_view()),
    path('change-password/', ChangePasswordView.as_view()),


]