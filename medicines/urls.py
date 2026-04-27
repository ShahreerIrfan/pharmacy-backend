from django.urls import path
from . import views

urlpatterns = [
    path('', views.MedicineListView.as_view(), name='medicine_list'),
    path('manage/', views.MedicineAdminListCreateView.as_view(), name='medicine_admin_list'),
    path('<int:pk>/', views.MedicineDetailView.as_view(), name='medicine_detail'),
    path('<int:pk>/manage/', views.MedicineAdminDetailView.as_view(), name='medicine_admin_detail'),
    path('categories/', views.CategoryListCreateView.as_view(), name='category_list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category_detail'),
    path('brands/', views.BrandListCreateView.as_view(), name='brand_list'),
    path('brands/<int:pk>/', views.BrandDetailView.as_view(), name='brand_detail'),
    path('suppliers/', views.SupplierListCreateView.as_view(), name='supplier_list'),
    path('suppliers/<int:pk>/', views.SupplierDetailView.as_view(), name='supplier_detail'),
]
