from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

SEED_USERS = [
    {
        'email': 'admin@medicare.com',
        'first_name': 'Admin',
        'last_name': 'User',
        'password': 'admin123',
        'role': 'admin',
        'is_staff': True,
        'is_superuser': True,
    },
    {
        'email': 'pharmacist@medicare.com',
        'first_name': 'Reza',
        'last_name': 'Ahmed',
        'password': 'pharma123',
        'role': 'pharmacist',
    },
    {
        'email': 'delivery@medicare.com',
        'first_name': 'Karim',
        'last_name': 'Hossain',
        'password': 'delivery123',
        'role': 'delivery',
    },
    {
        'email': 'customer@medicare.com',
        'first_name': 'Fatima',
        'last_name': 'Khan',
        'password': 'customer123',
        'role': 'customer',
    },
]


class Command(BaseCommand):
    help = 'Reset passwords for all seed users and ensure they are active'

    def handle(self, *args, **options):
        self.stdout.write('Resetting seed user passwords...\n')

        for u in SEED_USERS:
            try:
                user = User.objects.get(email=u['email'])
                user.set_password(u['password'])
                user.first_name = u['first_name']
                user.last_name = u['last_name']
                user.role = u['role']
                user.is_active = True
                user.is_staff = u.get('is_staff', False)
                user.is_superuser = u.get('is_superuser', False)
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'  ✓ {u["email"]} — password reset to "{u["password"]}"')
                )
            except User.DoesNotExist:
                # Create missing user
                from accounts.models import CustomerProfile
                user = User.objects.create_user(
                    email=u['email'],
                    first_name=u['first_name'],
                    last_name=u['last_name'],
                    password=u['password'],
                    role=u['role'],
                    is_active=True,
                    is_staff=u.get('is_staff', False),
                    is_superuser=u.get('is_superuser', False),
                )
                if u['role'] == 'customer':
                    CustomerProfile.objects.get_or_create(user=user)
                self.stdout.write(
                    self.style.SUCCESS(f'  + {u["email"]} — created with password "{u["password"]}"')
                )

        self.stdout.write('\n' + self.style.SUCCESS('Done! Credentials:'))
        self.stdout.write('  Admin:       admin@medicare.com       / admin123')
        self.stdout.write('  Pharmacist:  pharmacist@medicare.com  / pharma123')
        self.stdout.write('  Customer:    customer@medicare.com    / customer123')
        self.stdout.write('  Delivery:    delivery@medicare.com    / delivery123')
