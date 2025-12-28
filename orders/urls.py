from django.urls import path
from .views import *

urlpatterns = [
    path("orders/create/", CreateOrderView.as_view()),
    path("orders/verify-payment/", VerifyPaymentView.as_view()),
    path("orders/my-orders/", MyOrdersView.as_view()),
]
