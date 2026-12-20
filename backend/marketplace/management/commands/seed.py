from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Role, User
from marketplace import services
from marketplace.models import Project, Quote, RoofType

PASSWORD = "SolarMatch-Demo-1"


def make_quote(project, installer, kw, price, panels, warranty, kwh, manufacturer, message=""):
    return Quote.objects.create(
        project=project,
        installer=installer,
        system_size_kw=Decimal(kw),
        total_price=Decimal(price),
        panel_count=panels,
        warranty_years=warranty,
        annual_production_kwh=kwh,
        panel_manufacturer=manufacturer,
        message=message,
    )


class Command(BaseCommand):
    help = "Load demo users, projects and quotes."

    @transaction.atomic
    def handle(self, *args, **options):
        if User.objects.filter(email="homeowner@example.com").exists():
            self.stdout.write("Demo data is already loaded.")
            return

        alex = User.objects.create_user(
            "homeowner@example.com",
            PASSWORD,
            role=Role.HOMEOWNER,
            first_name="Alex",
            last_name="Morgan",
        )
        john = User.objects.create_user(
            "john.lee@example.com",
            PASSWORD,
            role=Role.HOMEOWNER,
            first_name="John",
            last_name="Lee",
        )
        sunny = User.objects.create_user(
            "installer@example.com",
            PASSWORD,
            role=Role.INSTALLER,
            first_name="Sam",
            last_name="Reed",
            company_name="Sunny Solar",
        )
        bright = User.objects.create_user(
            "bright@example.com",
            PASSWORD,
            role=Role.INSTALLER,
            first_name="Marc",
            last_name="Park",
            company_name="Bright Sun Energy",
        )

        oak = Project.objects.create(
            homeowner=alex,
            street_address="12 Oak Street",
            zip_code="94105",
            state="CA",
            monthly_bill=Decimal("180.00"),
            roof_type=RoofType.ASPHALT_SHINGLE,
            note="South-facing roof, no shade after 10am.",
        )
        make_quote(oak, sunny, "7.50", "21000.00", 19, 25, 10500, "REC")
        make_quote(
            oak,
            sunny,
            "10.00",
            "26500.00",
            25,
            30,
            14000,
            "REC",
            "Larger option that also covers a future EV charger.",
        )
        make_quote(oak, bright, "8.00", "19800.00", 20, 20, 11200, "Qcells")

        elm = Project.objects.create(
            homeowner=alex,
            street_address="7 Elm Road",
            zip_code="02139",
            state="MA",
            monthly_bill=Decimal("145.50"),
            roof_type=RoofType.METAL,
        )
        winner = make_quote(elm, sunny, "6.00", "17400.00", 15, 25, 7200, "REC")
        make_quote(elm, bright, "6.40", "18000.00", 16, 20, 7700, "Qcells")
        services.accept_quote(quote_id=winner.id, homeowner=alex, expected_version=1)

        pine = Project.objects.create(
            homeowner=john,
            street_address="400 Pine Avenue",
            zip_code="73301",
            state="TX",
            monthly_bill=Decimal("220.00"),
            roof_type=RoofType.TILE,
        )
        make_quote(pine, bright, "9.00", "23400.00", 23, 20, 13000, "Canadian Solar")
        Project.objects.create(
            homeowner=john,
            street_address="88 Cedar Lane",
            zip_code="95014",
            state="CA",
            monthly_bill=Decimal("95.00"),
            roof_type=RoofType.FLAT,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data loaded. Log in as homeowner@example.com or installer@example.com "
                f"with password {PASSWORD}"
            )
        )
