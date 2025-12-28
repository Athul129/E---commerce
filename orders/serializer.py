from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="variant.product.name", read_only=True
    )
    color = serializers.CharField(
        source="variant.color", read_only=True
    )

    class Meta:
        model = OrderItem
        fields = [
            "product_name",
            "color",
            "quantity",
            "price"
        ]


class MyOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "total_amount",
            "status",
            "created_at",
            "items"
        ]
