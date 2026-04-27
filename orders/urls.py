from django.urls import path
from . import views

urlpatterns = [
    path('', views.OrderListView.as_view(), name='order_list'),
    path('create/', views.OrderCreateView.as_view(), name='order_create'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order_detail'),
    path('<int:pk>/status/', views.OrderStatusUpdateView.as_view(), name='order_status_update'),
    path('coupons/', views.CouponListCreateView.as_view(), name='coupon_list'),
    path('coupons/<int:pk>/', views.CouponDetailView.as_view(), name='coupon_detail'),
]
