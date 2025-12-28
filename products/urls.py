from django.urls import path
from .views import *
urlpatterns = [
    path("categories/", CategoryListCreateView.as_view()),
    path("categories/<int:pk>/", CategoryDetailView.as_view()),
    path("products/", ProductListCreateView.as_view()),
    path("products/<int:pk>/", ProductDetailView.as_view()),
    path("products/<int:product_id>/variants/",ProductVariantCreateView.as_view()),
    path("variants/<int:pk>/",ProductVariantUpdateDeleteView.as_view()),
    path("cart/add/", AddToCartView.as_view()),
    path("cart/", CartListView.as_view()),
    path("cart/remove/", RemoveFromCartView.as_view()),
    path("products-with-variants/", ProductListWithVariantsView.as_view()),
    path("wishlist/toggle/", WishlistToggleView.as_view()),
    path("wishlist/", WishlistListView.as_view()),
]
