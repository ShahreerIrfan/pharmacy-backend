from rest_framework import generics, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Order, OrderItem, OrderStatusHistory, Coupon
from .serializers import (
    OrderSerializer, CreateOrderSerializer, OrderStatusUpdateSerializer, CouponSerializer
)
from cart.models import Cart
from prescriptions.models import Prescription
from payments.models import Payment
from accounts.permissions import IsAdmin, IsAdminOrPharmacist


class OrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'pharmacist'):
            qs = Order.objects.select_related('customer').prefetch_related('items').all()
            status = self.request.query_params.get('status')
            if status:
                qs = qs.filter(status=status)
            return qs
        return Order.objects.filter(customer=user).prefetch_related('items', 'status_history')


class OrderCreateView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            cart = Cart.objects.prefetch_related('items__medicine').get(user=request.user)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found.'}, status=400)

        if not cart.items.exists():
            return Response({'error': 'Cart is empty.'}, status=400)

        # Business rules
        for item in cart.items.all():
            medicine = item.medicine
            if medicine.stock_quantity == 0:
                return Response({'error': f'{medicine.name} is out of stock.'}, status=400)
            from django.utils import timezone
            if medicine.expiry_date and medicine.expiry_date < timezone.now().date():
                return Response({'error': f'{medicine.name} has expired.'}, status=400)
            if medicine.prescription_required:
                if not data.get('prescription_id'):
                    return Response(
                        {'error': f'{medicine.name} requires a valid prescription.'}, status=400
                    )

        subtotal = float(cart.subtotal)
        coupon_discount = 0
        coupon = None

        if data.get('coupon_id'):
            try:
                coupon = Coupon.objects.get(pk=data['coupon_id'], is_active=True)
                if coupon.type == 'percentage':
                    coupon_discount = subtotal * float(coupon.value) / 100
                    if coupon.max_discount:
                        coupon_discount = min(coupon_discount, float(coupon.max_discount))
                else:
                    coupon_discount = float(coupon.value)
                coupon.used_count += 1
                coupon.save()
            except Coupon.DoesNotExist:
                pass

        delivery_charge = 0 if subtotal >= 1000 else 60
        tax = round((subtotal - coupon_discount) * 0.05, 2)
        total = subtotal - coupon_discount + delivery_charge + tax

        prescription = None
        if data.get('prescription_id'):
            try:
                prescription = Prescription.objects.get(pk=data['prescription_id'], customer=request.user, status='approved')
            except Prescription.DoesNotExist:
                return Response({'error': 'Prescription not found or not approved.'}, status=400)

        order = Order.objects.create(
            customer=request.user,
            delivery_address=data['delivery_address'],
            payment_method=data['payment_method'],
            subtotal=subtotal,
            coupon_discount=coupon_discount,
            coupon=coupon,
            delivery_charge=delivery_charge,
            tax=tax,
            total=total,
            prescription=prescription,
            notes=data.get('notes', ''),
        )

        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                medicine=item.medicine,
                quantity=item.quantity,
                price=item.medicine.price,
                discount_price=item.medicine.discount_price,
            )
            item.medicine.stock_quantity -= item.quantity
            item.medicine.save()

        OrderStatusHistory.objects.create(order=order, status='pending', note='Order placed.', updated_by=request.user)
        Payment.objects.create(order=order, method=data['payment_method'], amount=total, status='pending')
        cart.items.all().delete()

        return Response(OrderSerializer(order, context={'request': request}).data, status=201)


class OrderDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'pharmacist', 'delivery'):
            return Order.objects.all()
        return Order.objects.filter(customer=user)


class OrderStatusUpdateView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order.status = serializer.validated_data['status']
        order.save()
        OrderStatusHistory.objects.create(
            order=order,
            status=order.status,
            note=serializer.validated_data.get('note', ''),
            updated_by=request.user,
        )
        return Response(OrderSerializer(order, context={'request': request}).data)


class CouponListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = CouponSerializer
    queryset = Coupon.objects.all()


class CouponDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = CouponSerializer
    queryset = Coupon.objects.all()
