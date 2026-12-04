from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ShopIndexView,
    ProductsListView,
    ProductDetailView,
    ProductCreateView,
    ProductUpdateView,
    ProductArchiveView,
    OrdersListView,
    OrderDetailView,
    OrderCreateView,
    OrderUpdateView,
    OrderDeleteView,
    handle_file_upload,
    orders_export,
    OrderViewSet,
    ProductViewSet,
    LatestProductsFeed,
    UserOrdersListView,
    user_orders_export,
)


app_name = 'shopapp'

router = DefaultRouter()

router.register(
    'products',
    ProductViewSet,
    basename='product'
)

router.register(
    'orders',
    OrderViewSet,
    basename='order'
)


urlpatterns = [
    path('', ShopIndexView.as_view(), name='index'),
    path('products/', ProductsListView.as_view(), name='products_list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('products/create/', ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/update/', ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/archive/', ProductArchiveView.as_view(), name='product_archive'),
    path('orders/', OrdersListView.as_view(), name='orders_list'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('orders/create/', OrderCreateView.as_view(), name='order_create'),
    path('orders/<int:pk>/update/', OrderUpdateView.as_view(), name='order_update'),
    path('orders/<int:pk>/delete/', OrderDeleteView.as_view(), name='order_delete'),
    path('upload/', handle_file_upload, name='file_upload'),
    path('orders/export/', orders_export, name='orders_export'),
    path('api/', include(router.urls)),
    path("products/latest/feed/", LatestProductsFeed(), name="latest_products_feed"),
    path("users/<int:user_id>/orders/", UserOrdersListView.as_view(), name="user_orders"),
    path("users/<int:user_id>/orders/export/", user_orders_export, name="user_orders_export"),
]
