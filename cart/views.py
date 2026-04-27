from rest_framework import views, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from medicines.models import Medicine
from orders.models import Coupon
from django.utils import timezone


class CartView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def get(self, request):
        cart = self.get_cart(request.user)
        serializer = CartSerializer(cart, context={'request': request})
        return Response(serializer.data)

    def delete(self, request):
        cart = self.get_cart(request.user)
        cart.items.all().delete()
        return Response({'message': 'Cart cleared.'})


class CartItemView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def post(self, request):
        cart = self.get_cart(request.user)
        medicine_id = request.data.get('medicine_id')
        quantity = int(request.data.get('quantity', 1))
        medicine = get_object_or_404(Medicine, pk=medicine_id)

        if medicine.stock_quantity == 0:
            return Response({'error': 'Medicine is out of stock.'}, status=400)
        if quantity > medicine.stock_quantity:
            return Response({'error': f'Only {medicine.stock_quantity} units available.'}, status=400)

        item, created = CartItem.objects.get_or_create(cart=cart, medicine=medicine)
        if not created:
            item.quantity = min(item.quantity + quantity, medicine.stock_quantity)
        else:
            item.quantity = quantity
        item.save()

        cart.refresh_from_db()
        return Response(CartSerializer(cart, context={'request': request}).data)

    def put(self, request, item_id):
        cart = self.get_cart(request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        quantity = int(request.data.get('quantity', 1))
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = min(quantity, item.medicine.stock_quantity)
            item.save()
        cart.refresh_from_db()
        return Response(CartSerializer(cart, context={'request': request}).data)

    def delete(self, request, item_id):
        cart = self.get_cart(request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        item.delete()
        cart.refresh_from_db()
        return Response(CartSerializer(cart, context={'request': request}).data)


class ApplyCouponView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get('code', '').upper()
        today = timezone.now().date()
        try:
            coupon = Coupon.objects.get(
                code=code, is_active=True,
                start_date__lte=today, end_date__gte=today
            )
        except Coupon.DoesNotExist:
            return Response({'error': 'Invalid or expired coupon.'}, status=400)

        cart, _ = Cart.objects.get_or_create(user=request.user)
        subtotal = float(cart.subtotal)
        if subtotal < float(coupon.min_order_amount):
            return Response({'error': f'Minimum order ৳{coupon.min_order_amount} required.'}, status=400)

        if coupon.type == 'percentage':
            discount = subtotal * float(coupon.value) / 100
            if coupon.max_discount:
                discount = min(discount, float(coupon.max_discount))
        else:
            discount = float(coupon.value)

        return Response({
            'coupon_id': coupon.id,
            'code': coupon.code,
            'type': coupon.type,
            'value': str(coupon.value),
            'discount': round(discount, 2),
        })
