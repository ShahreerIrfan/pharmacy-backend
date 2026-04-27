from rest_framework import generics, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Prescription
from .serializers import PrescriptionSerializer, PrescriptionReviewSerializer
from accounts.permissions import IsAdminOrPharmacist


class PrescriptionListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PrescriptionSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'pharmacist'):
            qs = Prescription.objects.select_related('customer', 'reviewed_by').all()
            status = self.request.query_params.get('status')
            if status:
                qs = qs.filter(status=status)
            return qs
        return Prescription.objects.filter(customer=user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)


class PrescriptionDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PrescriptionSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'pharmacist'):
            return Prescription.objects.all()
        return Prescription.objects.filter(customer=user)


class PrescriptionReviewView(views.APIView):
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]

    def post(self, request, pk):
        try:
            prescription = Prescription.objects.get(pk=pk)
        except Prescription.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        serializer = PrescriptionReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        prescription.status = serializer.validated_data['status']
        prescription.review_note = serializer.validated_data.get('review_note', '')
        prescription.reviewed_by = request.user
        prescription.reviewed_at = timezone.now()
        prescription.save()
        return Response(PrescriptionSerializer(prescription, context={'request': request}).data)
