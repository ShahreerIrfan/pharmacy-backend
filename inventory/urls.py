from django.urls import path
from . import views

urlpatterns = [
    path('batches/', views.InventoryBatchListCreateView.as_view(), name='inventory_batches'),
    path('low-stock/', views.LowStockView.as_view(), name='low_stock'),
    path('out-of-stock/', views.OutOfStockView.as_view(), name='out_of_stock'),
    path('near-expiry/', views.NearExpiryView.as_view(), name='near_expiry'),
    path('expired/', views.ExpiredMedicineView.as_view(), name='expired'),
]
