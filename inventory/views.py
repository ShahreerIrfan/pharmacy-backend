from rest_framework import generics, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import InventoryBatch
from .serializers import InventoryBatchSerializer
from medicines.models import Medicine
from medicines.serializers import MedicineListSerializer
from accounts.permissions import IsAdminOrPharmacist


class InventoryBatchListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    serializer_class = InventoryBatchSerializer

    def get_queryset(self):
        qs = InventoryBatch.objects.select_related('medicine', 'supplier', 'created_by').all()
        medicine_id = self.request.query_params.get('medicine')
        if medicine_id:
            qs = qs.filter(medicine_id=medicine_id)
        return qs

    def perform_create(self, serializer):
        batch = serializer.save(created_by=self.request.user)
        medicine = batch.medicine
        if batch.transaction_type == 'stock_in':
            medicine.stock_quantity += batch.quantity
        elif batch.transaction_type in ('stock_out', 'expired'):
            medicine.stock_quantity = max(0, medicine.stock_quantity - batch.quantity)
        elif batch.transaction_type == 'adjustment':
            medicine.stock_quantity = batch.quantity
        medicine.save()


class LowStockView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        medicines = Medicine.objects.filter(stock_quantity__gt=0, stock_quantity__lte=10, status='active')
        serializer = MedicineListSerializer(medicines, many=True, context={'request': request})
        return Response({'count': medicines.count(), 'results': serializer.data})


class OutOfStockView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        medicines = Medicine.objects.filter(stock_quantity=0, status='active')
        serializer = MedicineListSerializer(medicines, many=True, context={'request': request})
        return Response({'count': medicines.count(), 'results': serializer.data})


class NearExpiryView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        from datetime import timedelta
        threshold = timezone.now().date() + timedelta(days=90)
        medicines = Medicine.objects.filter(
            expiry_date__lte=threshold,
            expiry_date__gte=timezone.now().date(),
            status='active'
        )
        serializer = MedicineListSerializer(medicines, many=True, context={'request': request})
        return Response({'count': medicines.count(), 'results': serializer.data})


class ExpiredMedicineView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        today = timezone.now().date()
        medicines = Medicine.objects.filter(expiry_date__lt=today, status='active')
        serializer = MedicineListSerializer(medicines, many=True, context={'request': request})
        return Response({'count': medicines.count(), 'results': serializer.data})
