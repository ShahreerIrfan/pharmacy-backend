from rest_framework import views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import timedelta
from orders.models import Order
from medicines.models import Medicine
from accounts.models import User
from prescriptions.models import Prescription
from accounts.permissions import IsAdminOrPharmacist


class AdminDashboardView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        today = timezone.now().date()
        month_start = today.replace(day=1)
        threshold = today + timedelta(days=90)

        total_revenue = Order.objects.filter(status='delivered').aggregate(r=Sum('total'))['r'] or 0
        monthly_revenue = Order.objects.filter(
            status='delivered', created_at__date__gte=month_start
        ).aggregate(r=Sum('total'))['r'] or 0

        recent_orders = Order.objects.select_related('customer').order_by('-created_at')[:10]
        from orders.serializers import OrderSerializer
        recent_orders_data = OrderSerializer(recent_orders, many=True, context={'request': request}).data

        # Monthly sales for chart (last 12 months)
        monthly_sales = []
        for i in range(11, -1, -1):
            d = today - timedelta(days=i * 30)
            month = d.replace(day=1)
            next_month = (month.replace(day=28) + timedelta(days=4)).replace(day=1)
            rev = Order.objects.filter(
                status='delivered',
                created_at__date__gte=month,
                created_at__date__lt=next_month
            ).aggregate(r=Sum('total'))['r'] or 0
            orders_count = Order.objects.filter(
                created_at__date__gte=month,
                created_at__date__lt=next_month
            ).count()
            monthly_sales.append({
                'month': month.strftime('%b %Y'),
                'revenue': float(rev),
                'orders': orders_count,
            })

        # Order status distribution
        order_status_data = list(
            Order.objects.values('status').annotate(count=Count('id'))
        )

        return Response({
            'stats': {
                'total_revenue': float(total_revenue),
                'monthly_revenue': float(monthly_revenue),
                'total_orders': Order.objects.count(),
                'pending_orders': Order.objects.filter(status='pending').count(),
                'processing_orders': Order.objects.filter(status__in=['confirmed', 'processing', 'packed', 'shipped']).count(),
                'delivered_orders': Order.objects.filter(status='delivered').count(),
                'total_customers': User.objects.filter(role='customer').count(),
                'total_medicines': Medicine.objects.count(),
                'active_medicines': Medicine.objects.filter(status='active').count(),
                'low_stock': Medicine.objects.filter(stock_quantity__gt=0, stock_quantity__lte=10).count(),
                'out_of_stock': Medicine.objects.filter(stock_quantity=0).count(),
                'near_expiry': Medicine.objects.filter(expiry_date__lte=threshold, expiry_date__gte=today).count(),
                'expired': Medicine.objects.filter(expiry_date__lt=today).count(),
                'pending_prescriptions': Prescription.objects.filter(status='pending').count(),
                'total_staff': User.objects.filter(role__in=['pharmacist', 'delivery']).count(),
            },
            'monthly_sales': monthly_sales,
            'order_status_distribution': order_status_data,
            'recent_orders': recent_orders_data,
        })


class DeliveryDashboardView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        from delivery.models import Delivery
        from delivery.serializers import DeliverySerializer
        assigned = Delivery.objects.filter(delivery_person=user).exclude(status='delivered')
        completed = Delivery.objects.filter(delivery_person=user, status='delivered')
        return Response({
            'stats': {
                'assigned': assigned.count(),
                'completed': completed.count(),
                'in_transit': Delivery.objects.filter(delivery_person=user, status='in_transit').count(),
            },
            'active_deliveries': DeliverySerializer(
                assigned.select_related('order')[:10], many=True, context={'request': request}
            ).data,
        })
