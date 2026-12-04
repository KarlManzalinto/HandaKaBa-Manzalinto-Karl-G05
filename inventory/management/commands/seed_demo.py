from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from inventory.models import Category, InventoryItem

ACCOUNTS = [
    # username, first, last, is_admin, password
    ("admin_test", "Admin", "Tester", True, "AdminTest@12345"),
    ("household_test", "Maria", "Santos", False, "HouseTest@12345"),
    ("household2_test", "Juan", "Dela Cruz", False, "HouseTest@12345"),
]

# category sort position, name, qty, unit, days until expiry (None = no expiry)
ITEMS = [
    (0, "Bottled water", 12, "bottles", 200),
    (0, "Water jug", 2, "liters", None),
    (1, "Canned sardines", 8, "cans", 25),
    (1, "Instant noodles", 10, "packs", 120),
    (1, "Biscuits", 6, "packs", -5),
    (2, "First aid kit", 1, "sets", 300),
    (2, "Paracetamol", 2, "boxes", 15),
    (3, "Flashlight", 2, "pcs", None),
    (3, "AA batteries", 8, "pcs", 400),
    (4, "Photocopied IDs", 1, "sets", None),
]


class Command(BaseCommand):
    help = "Create test accounts (one per role) and sample go-bag items."

    def handle(self, *args, **options):
        today = timezone.localdate()
        cats = list(Category.objects.order_by("sort_order"))

        for username, first, last, is_admin, password in ACCOUNTS:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "email": f"{username}@example.com",
                },
            )
            user.is_staff = is_admin
            user.is_superuser = is_admin
            user.set_password(password)
            user.save()  # signal assigns the right role
            if not is_admin:
                user.profile.barangay = "Lahug"
                user.profile.household_size = 4
                user.profile.save()

        owner = User.objects.get(username="household_test")
        for idx, name, qty, unit, days in ITEMS:
            InventoryItem.objects.get_or_create(
                owner=owner,
                category=cats[idx],
                name=name,
                defaults={
                    "quantity": qty,
                    "unit": unit,
                    "expiry_date": None if days is None else today + timedelta(days=days),
                },
            )
        self.stdout.write(self.style.SUCCESS("Demo accounts and items ready."))