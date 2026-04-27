from rest_framework import serializers
from .models import Order, OrderItem, OrderStatusHistory, Coupon
from medicines.serializers import MedicineListSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    medicine_detail = MedicineListSerializer(source='medicine', read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'medicine', 'medicine_detail', 'quantity', 'price', 'discount_price', 'subtotal']


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    updated_by_name = serializers.CharField(source='updated_by.full_name', read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'status', 'note', 'updated_by_name', 'created_at']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_email = serializers.CharField(source='customer.email', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer', 'customer_name', 'customer_email',
            'status', 'subtotal', 'discount', 'delivery_charge', 'tax', 'total',
            'delivery_address', 'coupon', 'coupon_discount',
            'payment_method', 'notes', 'items', 'status_history',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'order_number', 'customer', 'created_at', 'updated_at']


class CreateOrderSerializer(serializers.Serializer):
    delivery_address = serializers.CharField()
    payment_method = serializers.ChoiceField(choices=['cod', 'card', 'mobile_banking', 'online'])
    coupon_id = serializers.IntegerField(required=False, allow_null=True)
    prescription_id = serializers.IntegerField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[
        'confirmed', 'processing', 'packed', 'shipped',
        'out_for_delivery', 'delivered', 'cancelled', 'returned'
    ])
    note = serializers.CharField(required=False, allow_blank=True)


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ['id', 'code', 'type', 'value', 'min_order_amount', 'max_discount',
                  'start_date', 'end_date', 'is_active', 'usage_limit', 'used_count']
