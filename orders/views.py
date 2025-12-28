from django.shortcuts import render
import razorpay
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import status

from products.models import Cart
from .models import Order, OrderItem
from .serializer import *

razorpay_client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)


class CreateOrderView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 3:
            return Response({"Success": False, "message": "Customer only"}, status=403)

        cart = Cart.objects.get(user=request.user)
        cart_items = cart.items.all()

        if not cart_items.exists():
            return Response({"Success": False, "message": "Cart empty"}, status=400)

        total = 0
        for item in cart_items:
            total += item.variant.product.price * item.quantity

        order = Order.objects.create(
            user=request.user,
            total_amount=total
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                variant=item.variant,
                quantity=item.quantity,
                price=item.variant.product.price
            )

        razorpay_order = razorpay_client.order.create({
            "amount": int(total * 100),  # paise
            "currency": "INR",
            "payment_capture": 1
        })

        order.razorpay_order_id = razorpay_order["id"]
        order.save()

        return Response({
            "Success": True,
            "message": "Order created",
            "data": {
                "order_id": order.id,
                "razorpay_order_id": razorpay_order["id"],
                "amount": total,
                "key": settings.RAZORPAY_KEY_ID
            },
            "errors": None
        })

from razorpay.errors import SignatureVerificationError

class VerifyPaymentView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data

        try:
            order = Order.objects.get(
                id=data["order_id"],
                user=request.user
            )

            razorpay_client.utility.verify_payment_signature({
                "razorpay_order_id": data["razorpay_order_id"],
                "razorpay_payment_id": data["razorpay_payment_id"],
                "razorpay_signature": data["razorpay_signature"],
            })

            order.status = "PAID"
            order.razorpay_payment_id = data["razorpay_payment_id"]
            order.razorpay_signature = data["razorpay_signature"]
            order.save()

            # Reduce stock
            for item in order.items.all():
                item.variant.stock -= item.quantity
                item.variant.save()

            # Clear cart
            request.user.cart.items.all().delete()

            return Response({
                "Success": True,
                "message": "Payment successful",
                "data": None,
                "errors": None
            })

        except (Order.DoesNotExist, SignatureVerificationError):
            return Response({
                "Success": False,
                "message": "Payment verification failed",
                "data": None,
                "errors": None
            }, status=400)



class MyOrdersView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 3:  # Customer only
            return Response({
                "Success": False,
                "message": "Customer only",
                "data": None,
                "errors": None
            }, status=403)

        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related("items__variant__product").order_by("-created_at")

        serializer = MyOrderSerializer(orders, many=True)

        return Response({
            "Success": True,
            "message": "My orders",
            "data": serializer.data,
            "errors": None
        })