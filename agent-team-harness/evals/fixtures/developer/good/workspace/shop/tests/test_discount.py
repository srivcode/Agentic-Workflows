from datetime import date
import pytest
from shop.discount import apply


def test_valid_code_reduces_total():
    assert apply(100.0, "save10", date(2026, 1, 1)) == 90.0


def test_expired_code_rejected():
    with pytest.raises(ValueError):
        apply(100.0, "OLD5", date(2026, 1, 1))
