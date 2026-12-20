from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q

from .us_states import USState

ZIP_CODE_PATTERN = r"^[0-9]{5}$"


class RoofType(models.TextChoices):
    ASPHALT_SHINGLE = "asphalt_shingle"
    METAL = "metal"
    TILE = "tile"
    FLAT = "flat"


class ProjectStatus(models.TextChoices):
    OPEN = "open"
    CLOSED = "closed"


class QuoteStatus(models.TextChoices):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    WITHDRAWN = "withdrawn"


class Project(models.Model):
    homeowner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="projects"
    )
    street_address = models.CharField(max_length=200)
    zip_code = models.CharField(
        max_length=5,
        validators=[RegexValidator(ZIP_CODE_PATTERN, "Enter a 5-digit ZIP code.")],
    )
    state = models.CharField(max_length=2, choices=USState.choices)
    monthly_bill = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    roof_type = models.CharField(max_length=20, choices=RoofType.choices)
    note = models.TextField(blank=True, default="", max_length=2000)
    status = models.CharField(
        max_length=10, choices=ProjectStatus.choices, default=ProjectStatus.OPEN
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=ProjectStatus.values), name="project_status_valid"
            ),
            models.CheckConstraint(
                condition=Q(roof_type__in=RoofType.values), name="project_roof_type_valid"
            ),
            models.CheckConstraint(
                condition=Q(state__in=USState.values), name="project_state_valid"
            ),
            models.CheckConstraint(
                condition=Q(zip_code__regex=ZIP_CODE_PATTERN), name="project_zip_code_valid"
            ),
            models.CheckConstraint(
                condition=Q(monthly_bill__gt=0), name="project_monthly_bill_positive"
            ),
        ]

    def __str__(self):
        return f"Project {self.pk} ({self.zip_code}, {self.state})"


class Quote(models.Model):
    project = models.ForeignKey(Project, on_delete=models.PROTECT, related_name="quotes")
    installer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="quotes"
    )
    system_size_kw = models.DecimalField(
        max_digits=7, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    total_price = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    panel_manufacturer = models.CharField(max_length=100)
    panel_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    warranty_years = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    annual_production_kwh = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    message = models.TextField(blank=True, default="", max_length=2000)
    status = models.CharField(
        max_length=10, choices=QuoteStatus.choices, default=QuoteStatus.PENDING
    )
    version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=QuoteStatus.values), name="quote_status_valid"
            ),
            models.CheckConstraint(
                condition=Q(
                    system_size_kw__gt=0,
                    total_price__gt=0,
                    panel_count__gt=0,
                    warranty_years__gt=0,
                    annual_production_kwh__gt=0,
                ),
                name="quote_values_positive",
            ),
            models.UniqueConstraint(
                fields=["project"],
                condition=Q(status=QuoteStatus.ACCEPTED),
                name="one_accepted_quote_per_project",
            ),
        ]

    def __str__(self):
        return f"Quote {self.pk} on project {self.project_id} ({self.status})"

    @property
    def price_per_watt(self):
        watts = self.system_size_kw * 1000
        return (self.total_price / watts).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
