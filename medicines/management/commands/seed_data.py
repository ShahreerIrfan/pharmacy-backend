from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from medicines.models import Category, Brand, Supplier, Medicine
from orders.models import Coupon
from accounts.models import CustomerProfile, StaffProfile
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with sample pharmacy data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')

        # ── Users ──────────────────────────────────────────────
        admin, _ = User.objects.get_or_create(
            email='admin@medicare.com',
            defaults={
                'username': 'admin', 'first_name': 'System', 'last_name': 'Admin',
                'role': 'admin', 'is_staff': True, 'is_superuser': True, 'phone': '+8801700000001',
            }
        )
        admin.set_password('admin123')
        admin.save()

        pharmacist, _ = User.objects.get_or_create(
            email='pharmacist@medicare.com',
            defaults={
                'username': 'pharmacist1', 'first_name': 'Rahim', 'last_name': 'Uddin',
                'role': 'pharmacist', 'phone': '+8801700000002',
            }
        )
        pharmacist.set_password('pharma123')
        pharmacist.save()
        StaffProfile.objects.get_or_create(
            user=pharmacist,
            defaults={'employee_id': 'EMP001', 'department': 'Pharmacy', 'joining_date': date(2022, 1, 15), 'qualification': 'B.Pharm'}
        )

        delivery_user, _ = User.objects.get_or_create(
            email='delivery@medicare.com',
            defaults={
                'username': 'delivery1', 'first_name': 'Karim', 'last_name': 'Khan',
                'role': 'delivery', 'phone': '+8801700000003',
            }
        )
        delivery_user.set_password('delivery123')
        delivery_user.save()

        customer, _ = User.objects.get_or_create(
            email='customer@medicare.com',
            defaults={
                'username': 'customer1', 'first_name': 'Farida', 'last_name': 'Begum',
                'role': 'customer', 'phone': '+8801700000004',
            }
        )
        customer.set_password('customer123')
        customer.save()
        CustomerProfile.objects.get_or_create(user=customer, defaults={'gender': 'female'})

        # ── Categories ─────────────────────────────────────────
        categories_data = [
            ('Antibiotics', 'antibiotics', '💊', 'Fight bacterial infections'),
            ('Pain Relief', 'pain-relief', '🩹', 'Analgesics and anti-inflammatory'),
            ('Vitamins & Supplements', 'vitamins', '🌿', 'Nutritional supplements'),
            ('Diabetes Care', 'diabetes', '💉', 'Blood sugar management'),
            ('Heart & BP', 'heart-bp', '❤️', 'Cardiovascular medicines'),
            ('Gastro & Digestive', 'gastro', '🫀', 'Digestive health'),
            ('Respiratory', 'respiratory', '🫁', 'Asthma, cough, cold'),
            ('Skin Care', 'skin-care', '🧴', 'Dermatology products'),
            ('Eye & Ear', 'eye-ear', '👁️', 'Ophthalmic and ear drops'),
            ('Allergy', 'allergy', '🌸', 'Antihistamines'),
        ]
        cats = {}
        for name, slug, icon, desc in categories_data:
            cat, _ = Category.objects.get_or_create(
                slug=slug, defaults={'name': name, 'icon': icon, 'description': desc}
            )
            cats[slug] = cat

        # ── Brands ─────────────────────────────────────────────
        brands_data = [
            ('Square Pharmaceuticals', 'Bangladesh'),
            ('Beximco Pharma', 'Bangladesh'),
            ('Incepta Pharma', 'Bangladesh'),
            ('ACI Limited', 'Bangladesh'),
            ('Opsonin Pharma', 'Bangladesh'),
            ('Renata Limited', 'Bangladesh'),
            ('Pfizer', 'USA'),
            ('Novartis', 'Switzerland'),
        ]
        brands = {}
        for name, country in brands_data:
            brand, _ = Brand.objects.get_or_create(name=name, defaults={'country': country})
            brands[name] = brand

        # ── Supplier ───────────────────────────────────────────
        supplier, _ = Supplier.objects.get_or_create(
            name='MediSupply BD',
            defaults={
                'contact_person': 'Rafiq Ahmed', 'phone': '+8801711111111',
                'email': 'supply@medisupply.com', 'city': 'Dhaka', 'country': 'Bangladesh',
            }
        )

        # ── Medicines ──────────────────────────────────────────
        medicines_data = [
            # name, generic, brand, category, price, discount, stock, form, strength, rx, image_url
            ('Napa 500mg', 'Paracetamol', 'Beximco Pharma', 'pain-relief', 5.00, None, 500, 'tablet', '500mg', False,
             'https://placehold.co/300x300/dbeafe/1d4ed8?text=Napa+500'),
            ('Seclo 20mg', 'Omeprazole', 'Square Pharmaceuticals', 'gastro', 8.00, 7.00, 300, 'capsule', '20mg', False,
             'https://placehold.co/300x300/dcfce7/15803d?text=Seclo+20'),
            ('Amdocal 5mg', 'Amlodipine', 'ACI Limited', 'heart-bp', 6.00, None, 200, 'tablet', '5mg', True,
             'https://placehold.co/300x300/fce7f3/9d174d?text=Amdocal'),
            ('Metformin 500mg', 'Metformin HCl', 'Incepta Pharma', 'diabetes', 4.00, None, 400, 'tablet', '500mg', True,
             'https://placehold.co/300x300/fef9c3/854d0e?text=Metformin'),
            ('Azithro 500mg', 'Azithromycin', 'Square Pharmaceuticals', 'antibiotics', 35.00, 30.00, 150, 'tablet', '500mg', True,
             'https://placehold.co/300x300/ffe4e6/9f1239?text=Azithro'),
            ('Cetirizine 10mg', 'Cetirizine HCl', 'Renata Limited', 'allergy', 6.00, None, 250, 'tablet', '10mg', False,
             'https://placehold.co/300x300/e0f2fe/0369a1?text=Cetirizine'),
            ('Vitamin C 500mg', 'Ascorbic Acid', 'Opsonin Pharma', 'vitamins', 12.00, 10.00, 600, 'tablet', '500mg', False,
             'https://placehold.co/300x300/fef3c7/92400e?text=Vit+C'),
            ('Salbutamol Inhaler', 'Salbutamol', 'Beximco Pharma', 'respiratory', 120.00, 110.00, 80, 'inhaler', '100mcg', True,
             'https://placehold.co/300x300/f0fdf4/166534?text=Salbutamol'),
            ('Clopitab 75mg', 'Clopidogrel', 'ACI Limited', 'heart-bp', 18.00, None, 180, 'tablet', '75mg', True,
             'https://placehold.co/300x300/fdf2f8/7e22ce?text=Clopitab'),
            ('Atorva 20mg', 'Atorvastatin', 'Square Pharmaceuticals', 'heart-bp', 22.00, 20.00, 160, 'tablet', '20mg', True,
             'https://placehold.co/300x300/f0fdf4/14532d?text=Atorva'),
            ('Insulin Glargine', 'Insulin Glargine', 'Pfizer', 'diabetes', 850.00, 800.00, 50, 'injection', '100IU/mL', True,
             'https://placehold.co/300x300/fff7ed/9a3412?text=Insulin'),
            ('Amoxicillin 500mg', 'Amoxicillin', 'Incepta Pharma', 'antibiotics', 15.00, None, 200, 'capsule', '500mg', True,
             'https://placehold.co/300x300/fce7f3/831843?text=Amoxicillin'),
            ('Ranitidine 150mg', 'Ranitidine HCl', 'Opsonin Pharma', 'gastro', 5.00, None, 350, 'tablet', '150mg', False,
             'https://placehold.co/300x300/ecfdf5/064e3b?text=Ranitidine'),
            ('Betamethasone Cream', 'Betamethasone', 'Renata Limited', 'skin-care', 65.00, 60.00, 90, 'cream', '0.1%', True,
             'https://placehold.co/300x300/fdf4ff/6b21a8?text=Beta+Cream'),
            ('Ciprofloxacin 500mg', 'Ciprofloxacin', 'Beximco Pharma', 'antibiotics', 20.00, 18.00, 120, 'tablet', '500mg', True,
             'https://placehold.co/300x300/eff6ff/1e3a8a?text=Cipro'),
            ('Zinc 20mg', 'Zinc Sulfate', 'ACI Limited', 'vitamins', 8.00, None, 400, 'tablet', '20mg', False,
             'https://placehold.co/300x300/fefce8/713f12?text=Zinc'),
            ('Chlorpheniramine 4mg', 'Chlorpheniramine Maleate', 'Square Pharmaceuticals', 'allergy', 3.00, None, 500, 'tablet', '4mg', False,
             'https://placehold.co/300x300/f0f9ff/0c4a6e?text=Chlor'),
            ('Eye Drop Ciprofloxacin', 'Ciprofloxacin', 'Opsonin Pharma', 'eye-ear', 45.00, 40.00, 70, 'drops', '0.3%', True,
             'https://placehold.co/300x300/ecfdf5/052e16?text=Eye+Drop'),
            ('Vitamin D3 1000IU', 'Cholecalciferol', 'Novartis', 'vitamins', 28.00, 25.00, 300, 'capsule', '1000IU', False,
             'https://placehold.co/300x300/fffbeb/78350f?text=Vit+D3'),
            ('Montelukast 10mg', 'Montelukast Sodium', 'Incepta Pharma', 'respiratory', 18.00, None, 140, 'tablet', '10mg', True,
             'https://placehold.co/300x300/f0fdf4/14532d?text=Montelukast'),
            ('Napa Extra 500mg', 'Paracetamol + Caffeine', 'Beximco Pharma', 'pain-relief', 7.00, None, 450, 'tablet', '500mg+65mg', False,
             'https://placehold.co/300x300/dbeafe/1e3a8a?text=Napa+Extra'),
            ('Pantoprazole 40mg', 'Pantoprazole', 'Square Pharmaceuticals', 'gastro', 12.00, 10.00, 220, 'tablet', '40mg', False,
             'https://placehold.co/300x300/dcfce7/14532d?text=Pantoprazole'),
        ]

        skus = set()
        for idx, item in enumerate(medicines_data, start=1):
            name, generic, brand_name, cat_slug, price, disc, stock, form, strength, rx, img = item
            sku = f'SKU{idx:04d}'
            while sku in skus:
                sku = f'SKU{random.randint(1000, 9999)}'
            skus.add(sku)
            Medicine.objects.get_or_create(
                sku=sku,
                defaults={
                    'name': name,
                    'generic_name': generic,
                    'brand': brands.get(brand_name),
                    'category': cats.get(cat_slug),
                    'price': price,
                    'discount_price': disc,
                    'stock_quantity': stock,
                    'dosage_form': form,
                    'strength': strength,
                    'prescription_required': rx,
                    'image_url': img,
                    'manufacturer': brand_name,
                    'expiry_date': date.today() + timedelta(days=random.randint(180, 730)),
                    'usage_instructions': f'Take as directed by your physician. Store in cool dry place.',
                    'status': 'active',
                    'is_featured': idx <= 6,
                }
            )

        # ── Coupons ────────────────────────────────────────────
        Coupon.objects.get_or_create(code='SAVE10', defaults={
            'type': 'percentage', 'value': 10, 'min_order_amount': 200,
            'max_discount': 100, 'start_date': date.today(),
            'end_date': date.today() + timedelta(days=365), 'is_active': True,
        })
        Coupon.objects.get_or_create(code='FLAT50', defaults={
            'type': 'fixed', 'value': 50, 'min_order_amount': 500,
            'start_date': date.today(),
            'end_date': date.today() + timedelta(days=365), 'is_active': True,
        })
        Coupon.objects.get_or_create(code='WELCOME20', defaults={
            'type': 'percentage', 'value': 20, 'min_order_amount': 100,
            'max_discount': 200, 'start_date': date.today(),
            'end_date': date.today() + timedelta(days=365), 'is_active': True,
        })

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Seed complete!\n'
            '   Admin:       admin@medicare.com / admin123\n'
            '   Pharmacist:  pharmacist@medicare.com / pharma123\n'
            '   Delivery:    delivery@medicare.com / delivery123\n'
            '   Customer:    customer@medicare.com / customer123\n'
            f'   Medicines:   {Medicine.objects.count()} seeded\n'
            f'   Categories:  {Category.objects.count()} seeded\n'
        ))
