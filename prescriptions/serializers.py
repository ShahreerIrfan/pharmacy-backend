from rest_framework import serializers
from .models import Prescription
from django.contrib.auth import get_user_model

User = get_user_model()


class PrescriptionSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_email = serializers.CharField(source='customer.email', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.full_name', read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Prescription
        fields = [
            'id', 'customer', 'customer_name', 'customer_email',
            'image', 'image_url', 'notes', 'status',
            'reviewed_by', 'reviewed_by_name', 'review_note', 'reviewed_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'customer', 'status', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


class PrescriptionReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['approved', 'rejected'])
    review_note = serializers.CharField(required=False, allow_blank=True)
