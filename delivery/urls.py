from django.urls import path
from . import views

urlpatterns = [
    path('', views.DeliveryListCreateView.as_view(), name='delivery_list'),
    path('<int:pk>/', views.DeliveryDetailView.as_view(), name='delivery_detail'),
    path('<int:pk>/status/', views.DeliveryStatusUpdateView.as_view(), name='delivery_status'),
]
