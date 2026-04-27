from django.urls import path
from . import views

urlpatterns = [
    path('admin/', views.AdminDashboardView.as_view(), name='admin_dashboard'),
    path('delivery/', views.DeliveryDashboardView.as_view(), name='delivery_dashboard'),
]
