from rest_framework import serializers
from .models import *

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'created_at']



class ProductSerializer(serializers.ModelSerializer):
    seller=serializers.CharField(source='seller.full_name', read_only=True)
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "description",
            "price",
            "category",
            "seller",
            "created_at"
        ]

class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "product",
            "color",
            "stock",
        ]
        read_only_fields = ["product"]



class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="variant.product.name", read_only=True
    )
    color = serializers.CharField(source="variant.color", read_only=True)
    price = serializers.DecimalField(
        source="variant.product.price",
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = [
            "id",
            "variant",
            "product_name",
            "color",
            "price",
            "quantity",
        ]




class ProductVariantListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "color",
            "stock",
        ]

class ProductListWithVariantsSerializer(serializers.ModelSerializer):
    seller = serializers.CharField(source="seller.full_name", read_only=True)
    variants = ProductVariantListSerializer(many=True, read_only=True)
    category=serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "description",
            "price",
            "category",
            "seller",
            "variants",
            "created_at",
        ]


class WishlistSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(
        source="product.name", read_only=True
    )
    price = serializers.DecimalField(
        source="product.price",
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    seller = serializers.CharField(
        source="product.seller.full_name",
        read_only=True
    )

    class Meta:
        model = Wishlist
        fields = [
            "id",
            "product",
            "product_name",
            "price",
            "seller",
            "created_at",
        ]
