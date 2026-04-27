from rest_framework import generics, filters
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as dj_filters
from .models import Medicine, Category, Brand, Supplier
from .serializers import (
    MedicineSerializer, MedicineListSerializer,
    CategorySerializer, BrandSerializer, SupplierSerializer,
)
from accounts.permissions import IsAdmin, IsAdminOrPharmacist, IsAdminOrReadOnly


class MedicineFilter(dj_filters.FilterSet):
    min_price = dj_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = dj_filters.NumberFilter(field_name='price', lookup_expr='lte')
    category = dj_filters.CharFilter(field_name='category__slug')
    in_stock = dj_filters.BooleanFilter(method='filter_in_stock')

    class Meta:
        model = Medicine
        fields = ['category', 'brand', 'dosage_form', 'prescription_required', 'status', 'is_featured']

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(stock_quantity__gt=0)
        return queryset.filter(stock_quantity=0)


class MedicineListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = MedicineListSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = MedicineFilter
    search_fields = ['name', 'generic_name', 'description', 'sku']
    ordering_fields = ['name', 'price', 'created_at', 'stock_quantity']
    ordering = ['name']

    def get_queryset(self):
        return Medicine.objects.select_related('category', 'brand').filter(status='active')


class MedicineAdminListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = MedicineFilter
    search_fields = ['name', 'generic_name', 'sku', 'barcode']
    ordering_fields = ['name', 'price', 'stock_quantity', 'created_at', 'expiry_date']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return MedicineListSerializer
        return MedicineSerializer

    def get_queryset(self):
        return Medicine.objects.select_related('category', 'brand').all()


class MedicineDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = MedicineSerializer
    queryset = Medicine.objects.select_related('category', 'brand').all()


class MedicineAdminDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    serializer_class = MedicineSerializer
    queryset = Medicine.objects.select_related('category', 'brand').all()


class CategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminOrReadOnly]
    serializer_class = CategorySerializer
    pagination_class = None
    queryset = Category.objects.filter(is_active=True)


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = CategorySerializer
    queryset = Category.objects.all()


class BrandListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminOrReadOnly]
    serializer_class = BrandSerializer
    pagination_class = None
    queryset = Brand.objects.filter(is_active=True)


class BrandDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = BrandSerializer
    queryset = Brand.objects.all()


class SupplierListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    serializer_class = SupplierSerializer
    pagination_class = None
    queryset = Supplier.objects.filter(is_active=True)


class SupplierDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = SupplierSerializer
    queryset = Supplier.objects.all()
