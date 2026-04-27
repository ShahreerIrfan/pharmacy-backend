from rest_framework import generics, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Delivery
from .serializers import DeliverySerializer, DeliveryStatusUpdateSerializer
from accounts.permissions import IsAdmin, IsDeliveryPerson
from orders.models import Order


class DeliveryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DeliverySerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Delivery.objects.select_related('order', 'delivery_person').all()
        return Delivery.objects.filter(delivery_person=user)


class DeliveryDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DeliverySerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Delivery.objects.all()
        return Delivery.objects.filter(delivery_person=user)


class DeliveryStatusUpdateView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        delivery = get_object_or_404(Delivery, pk=pk)
        user = request.user
        if user.role not in ('admin', 'delivery') and delivery.delivery_person != user:
            return Response({'error': 'Permission denied.'}, status=403)
        serializer = DeliveryStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        delivery.status = serializer.validated_data['status']
        delivery.notes = serializer.validated_data.get('notes', '')
        if delivery.status == 'delivered':
            delivery.actual_date = timezone.now()
            delivery.order.status = 'delivered'
            delivery.order.save()
        delivery.save()
        return Response(DeliverySerializer(delivery, context={'request': request}).data)
