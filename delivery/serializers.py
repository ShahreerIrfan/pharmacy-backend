from rest_framework import serializers
from .models import Delivery
from orders.serializers import OrderSerializer


class DeliverySerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    order_address = serializers.CharField(source='order.delivery_address', read_only=True)
    order_total = serializers.DecimalField(source='order.total', max_digits=10, decimal_places=2, read_only=True)
    delivery_person_name = serializers.CharField(source='delivery_person.full_name', read_only=True)
    customer_name = serializers.CharField(source='order.customer.full_name', read_only=True)
    customer_phone = serializers.CharField(source='order.customer.phone', read_only=True)

    class Meta:
        model = Delivery
        fields = [
            'id', 'order', 'order_number', 'order_address', 'order_total',
            'customer_name', 'customer_phone',
            'delivery_person', 'delivery_person_name',
            'status', 'estimated_date', 'actual_date', 'notes', 'tracking_number',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DeliveryStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['picked_up', 'in_transit', 'delivered', 'failed', 'returned'])
    notes = serializers.CharField(required=False, allow_blank=True)
