from django.urls import path
from .views import ProductListView, ProductDetailView, ProductSearchView

app_name = "home"

urlpatterns = [
    path("", ProductListView.as_view(), name="home"),
    path('search/', ProductSearchView.as_view(), name="search"),
    path("<str:slug>", ProductDetailView.as_view(), name="product_detail"),
    path(
        "category/<str:category_slug>",
        ProductListView.as_view(),
        name="products_filter",
    ),
]
