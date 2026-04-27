from django.urls import path
from . import views

urlpatterns = [
    path('', views.CartView.as_view(), name='cart'),
    path('items/', views.CartItemView.as_view(), name='cart_add'),
    path('items/<int:item_id>/', views.CartItemView.as_view(), name='cart_item'),
    path('apply-coupon/', views.ApplyCouponView.as_view(), name='apply_coupon'),
]
