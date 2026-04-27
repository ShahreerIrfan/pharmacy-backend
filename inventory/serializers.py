from rest_framework import serializers
from .models import InventoryBatch
from medicines.serializers import MedicineListSerializer


class InventoryBatchSerializer(serializers.ModelSerializer):
    medicine_name = serializers.CharField(source='medicine.name', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)

    class Meta:
        model = InventoryBatch
        fields = [
            'id', 'medicine', 'medicine_name', 'batch_number', 'quantity',
            'transaction_type', 'manufacturing_date', 'expiry_date',
            'supplier', 'supplier_name', 'purchase_price', 'notes',
            'created_by', 'created_by_name', 'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'created_by']
