from rest_framework import serializers
from .models import Medicine, Category, Brand, Supplier


class CategorySerializer(serializers.ModelSerializer):
    medicine_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'image', 'is_active', 'medicine_count']

    def get_medicine_count(self, obj):
        return obj.medicines.filter(status='active').count()


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'description', 'country', 'logo', 'is_active']


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'contact_person', 'phone', 'email', 'address', 'city', 'country', 'is_active']


class MedicineSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    effective_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)
    image_display = serializers.SerializerMethodField()

    class Meta:
        model = Medicine
        fields = [
            'id', 'name', 'generic_name', 'brand', 'brand_name', 'category', 'category_name',
            'description', 'price', 'discount_price', 'effective_price', 'discount_percentage',
            'stock_quantity', 'dosage_form', 'strength', 'manufacturer', 'expiry_date',
            'prescription_required', 'side_effects', 'usage_instructions', 'storage_instructions',
            'image', 'image_url', 'image_display', 'sku', 'barcode', 'status',
            'is_featured', 'is_low_stock', 'is_out_of_stock', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_image_display(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        if obj.image_url:
            return obj.image_url
        return f"https://placehold.co/300x300/e0f2fe/0369a1?text={obj.name.replace(' ', '+')}"


class MedicineListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    effective_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)
    image_display = serializers.SerializerMethodField()

    class Meta:
        model = Medicine
        fields = [
            'id', 'name', 'generic_name', 'brand_name', 'category_name',
            'price', 'discount_price', 'effective_price', 'discount_percentage',
            'stock_quantity', 'dosage_form', 'strength', 'image_display',
            'prescription_required', 'status', 'is_featured', 'is_low_stock', 'is_out_of_stock',
        ]

    def get_image_display(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        if obj.image_url:
            return obj.image_url
        return f"https://placehold.co/300x300/e0f2fe/0369a1?text={obj.name.replace(' ', '+')}"
