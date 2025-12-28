from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from .models import *
from .serializer import *
from django.db.models import ProtectedError

class CategoryListCreateView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response({
            "Success": True,
            "message": "Category list",
            "data": serializer.data,
            "errors": None
        })

    def post(self, request):

        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "Success": True,
                "message": "Category created",
                "data": serializer.data,
                "errors": None
            }, status=201)

        return Response({
            "Success": False,
            "message": "Validation error",
            "data": None,
            "errors": serializer.errors
        }, status=400)


class CategoryDetailView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):

        try:
            category = Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Category not found",
                "data": None,
                "errors": None
            }, status=404)

        serializer = CategorySerializer(category, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "Success": True,
                "message": "Category updated",
                "data": serializer.data,
                "errors": None
            })

        return Response({
            "Success": False,
            "message": "Update failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)

    def delete(self, request, pk):

        try:
            category = Category.objects.get(pk=pk)
            category.delete()
            return Response({
                "Success": True,
                "message": "Category deleted",
                "data": None,
                "errors": None
            })
        except Category.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Category not found",
                "data": None,
                "errors": None
            }, status=404)
        except ProtectedError:
            return Response({
                "Success": False,
                "message": "Cannot delete category. Products exist.",
                "data": None,
                "errors": None
            }, status=400)


class ProductListCreateView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response({
            "Success": True,
            "message": "Product list",
            "data": serializer.data,
            "errors": None
        })

    def post(self, request):
        if request.user.role != 2: 
            return Response({
                "Success": False,
                "message": "Seller only",
                "data": None,
                "errors": None
            }, status=403)

        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(seller=request.user)
            return Response({
                "Success": True,
                "message": "Product created",
                "data": serializer.data,
                "errors": None
            }, status=201)

        return Response({
            "Success": False,
            "message": "Validation error",
            "data": None,
            "errors": serializer.errors
        }, status=400)


class ProductDetailView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Product not found",
                "data": None,
                "errors": None
            }, status=404)

        if request.user.role != 2 or product.seller != request.user:
            return Response({
                "Success": False,
                "message": "Not allowed",
                "data": None,
                "errors": None
            }, status=403)

        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "Success": True,
                "message": "Product updated",
                "data": serializer.data,
                "errors": None
            })

        return Response({
            "Success": False,
            "message": "Update failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)

    def delete(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Product not found",
                "data": None,
                "errors": None
            }, status=404)

        if request.user.role != 2 or product.seller != request.user:
            return Response({
                "Success": False,
                "message": "Not allowed",
                "data": None,
                "errors": None
            }, status=403)

        product.delete()
        return Response({
            "Success": True,
            "message": "Product deleted",
            "data": None,
            "errors": None
        })


class ProductVariantCreateView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, product_id):
        if request.user.role != 2:  # Seller only
            return Response({
                "Success": False,
                "message": "Seller only",
                "data": None,
                "errors": None
            }, status=403)

        try:
            product = Product.objects.get(id=product_id, seller=request.user)
        except Product.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Product not found",
                "data": None,
                "errors": None
            }, status=404)

        serializer = ProductVariantSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(product=product)
            return Response({
                "Success": True,
                "message": "Variant created",
                "data": serializer.data,
                "errors": None
            }, status=201)

        return Response({
            "Success": False,
            "message": "Validation error",
            "data": None,
            "errors": serializer.errors
        }, status=400)

class ProductVariantUpdateDeleteView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        try:
            variant = ProductVariant.objects.get(pk=pk)
        except ProductVariant.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Variant not found",
                "data": None,
                "errors": None
            }, status=404)

        if request.user.role != 2 or variant.product.seller != request.user:
            return Response({
                "Success": False,
                "message": "Not allowed",
                "data": None,
                "errors": None
            }, status=403)

        serializer = ProductVariantSerializer(variant, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "Success": True,
                "message": "Variant updated",
                "data": serializer.data,
                "errors": None
            })

        return Response({
            "Success": False,
            "message": "Update failed",
            "data": None,
            "errors": serializer.errors
        }, status=400)

    def delete(self, request, pk):
        try:
            variant = ProductVariant.objects.get(pk=pk)
        except ProductVariant.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Variant not found",
                "data": None,
                "errors": None
            }, status=404)

        if request.user.role != 2 or variant.product.seller != request.user:
            return Response({
                "Success": False,
                "message": "Not allowed",
                "data": None,
                "errors": None
            }, status=403)

        variant.delete()
        return Response({
            "Success": True,
            "message": "Variant deleted",
            "data": None,
            "errors": None
        })
        
class ProductListWithVariantsView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        products = Product.objects.prefetch_related("variants").all()
        serializer = ProductListWithVariantsSerializer(products, many=True)

        return Response({
            "Success": True,
            "message": "Product list with variants",
            "data": serializer.data,
            "errors": None
        })       

class AddToCartView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 3:  # Customer only
            return Response({
                "Success": False,
                "message": "Customer only",
                "data": None,
                "errors": None
            }, status=403)

        variant_id = request.data.get("variant")
        quantity = int(request.data.get("quantity", 1))

        try:
            variant = ProductVariant.objects.get(id=variant_id)
        except ProductVariant.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Variant not found",
                "data": None,
                "errors": None
            }, status=404)

        if quantity > variant.stock:
            return Response({
                "Success": False,
                "message": "Insufficient stock",
                "data": None,
                "errors": None
            }, status=400)

        cart, _ = Cart.objects.get_or_create(user=request.user)

        item, created = CartItem.objects.get_or_create(
            cart=cart, variant=variant,
            defaults={"quantity": quantity}
        )

        if not created:
            if item.quantity + quantity > variant.stock:
                return Response({
                    "Success": False,
                    "message": "Insufficient stock",
                    "data": None,
                    "errors": None
                }, status=400)
            item.quantity += quantity
            item.save()

        return Response({
            "Success": True,
            "message": "Added to cart",
            "data": None,
            "errors": None
        }, status=200)


class CartListView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 3:
            return Response({
                "Success": False,
                "message": "Customer only",
                "data": None,
                "errors": None
            }, status=403)

        cart, _ = Cart.objects.get_or_create(user=request.user)
        serializer = CartItemSerializer(cart.items.all(), many=True)

        return Response({
            "Success": True,
            "message": "Cart items",
            "data": serializer.data,
            "errors": None
        })


class RemoveFromCartView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 3:
            return Response({
                "Success": False,
                "message": "Customer only",
                "data": None,
                "errors": None
            }, status=403)

        item_id = request.data.get("item_id")

        try:
            item = CartItem.objects.get(id=item_id, cart__user=request.user)
        except CartItem.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Cart item not found",
                "data": None,
                "errors": None
            }, status=404)

        item.delete()
        return Response({
            "Success": True,
            "message": "Removed from cart",
            "data": None,
            "errors": None
        })        
    



class WishlistToggleView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 3:  # Customer only
            return Response({
                "Success": False,
                "message": "Customer only",
                "data": None,
                "errors": None
            }, status=403)

        product_id = request.data.get("product")

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({
                "Success": False,
                "message": "Product not found",
                "data": None,
                "errors": None
            }, status=404)

        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )

        if not created:
            wishlist_item.delete()
            return Response({
                "Success": True,
                "message": "Removed from wishlist",
                "data": None,
                "errors": None
            })

        return Response({
            "Success": True,
            "message": "Added to wishlist",
            "data": None,
            "errors": None
        })


class WishlistListView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 3:
            return Response({
                "Success": False,
                "message": "Customer only",
                "data": None,
                "errors": None
            }, status=403)

        items = Wishlist.objects.filter(user=request.user)
        serializer = WishlistSerializer(items, many=True)

        return Response({
            "Success": True,
            "message": "Wishlist items",
            "data": serializer.data,
            "errors": None
        })

