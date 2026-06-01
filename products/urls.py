from django.urls import path
from .views import ProductListView, ProductDetailView

urlpatterns = [
    path("products", ProductListView.as_view(), name="product-list"),
    path("products/", ProductListView.as_view()),
    path("products/<uuid:pk>/", ProductDetailView.as_view(), name="product-detail"),
]
