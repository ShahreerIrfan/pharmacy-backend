from django.urls import path
from . import views

urlpatterns = [
    path('sales/', views.SalesReportView.as_view(), name='sales_report'),
    path('inventory/', views.InventoryReportView.as_view(), name='inventory_report'),
    path('customers/', views.CustomerReportView.as_view(), name='customer_report'),
]
