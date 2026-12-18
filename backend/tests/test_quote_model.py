from decimal import Decimal

import pytest

from marketplace.models import Quote
from django.db import IntegrityError

VALID_QUOTE = {
    "system_size_kw": Decimal("7.50"),
    "total_price": Decimal("21000.00"),
    "panel_manufacturer": "SunPower",
    "panel_count": 18,
    "warranty_years": 25,
    "annual_production_kwh": 10500,
}


@pytest.mark.parametrize(
    ("total_price", "system_size_kw", "expected"),
    [
        ("21000.00", "7.50", "2.80"),
        ("20000.00", "7.00", "2.86"),
        ("10050.00", "2.00", "5.03"),
    ],
)
def test_price_per_watt(total_price, system_size_kw, expected):
    quote = Quote(total_price=Decimal(total_price), system_size_kw=Decimal(system_size_kw))

    assert quote.price_per_watt == Decimal(expected)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("system_size_kw", Decimal("0.00")),
        ("total_price", Decimal("-1.00")),
    ],
)
def test_database_refuses_nonsense_quote_values(project, installer, field, value):
    with pytest.raises(IntegrityError, match="quote_values_positive"):
        Quote.objects.create(
            project=project, installer=installer, **{**VALID_QUOTE, field: value}
        )
