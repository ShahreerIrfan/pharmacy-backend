from rest_framework import views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from datetime import timedelta, date
from orders.models import Order, OrderItem
from medicines.models import Medicine
from accounts.models import User
from prescriptions.models import Prescription
from accounts.permissions import IsAdminOrPharmacist


class SalesReportView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        orders = Order.objects.filter(created_at__gte=start_date, status='delivered')

        daily_sales = []
        for i in range(days):
            day = (timezone.now() - timedelta(days=i)).date()
            day_orders = orders.filter(created_at__date=day)
            daily_sales.append({
                'date': str(day),
                'revenue': float(day_orders.aggregate(r=Sum('total'))['r'] or 0),
                'orders': day_orders.count(),
            })
        daily_sales.reverse()

        return Response({
            'total_revenue': float(orders.aggregate(r=Sum('total'))['r'] or 0),
            'total_orders': orders.count(),
            'avg_order_value': float(orders.aggregate(a=Avg('total'))['a'] or 0),
            'daily_sales': daily_sales,
        })


class InventoryReportView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        today = timezone.now().date()
        threshold = today + timedelta(days=90)
        return Response({
            'total_medicines': Medicine.objects.count(),
            'active_medicines': Medicine.objects.filter(status='active').count(),
            'low_stock': Medicine.objects.filter(stock_quantity__gt=0, stock_quantity__lte=10).count(),
            'out_of_stock': Medicine.objects.filter(stock_quantity=0).count(),
            'near_expiry': Medicine.objects.filter(expiry_date__lte=threshold, expiry_date__gte=today).count(),
            'expired': Medicine.objects.filter(expiry_date__lt=today).count(),
        })


class CustomerReportView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def get(self, request):
        customers = User.objects.filter(role='customer')
        top_customers = (
            Order.objects.filter(status='delivered')
            .values('customer__first_name', 'customer__last_name', 'customer__email')
            .annotate(total_orders=Count('id'), total_spent=Sum('total'))
            .order_by('-total_spent')[:10]
        )
        return Response({
            'total_customers': customers.count(),
            'top_customers': list(top_customers),
        })
