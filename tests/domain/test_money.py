import pytest

from app.domain.value_objects.money import Money


def test_money_creation():
    m = Money(100.0)
    assert m.amount == 100.0
    assert m.currency == "USD"


def test_money_negative_raises():
    with pytest.raises(ValueError):
        Money(-10.0)


def test_exceeds_true():
    assert Money(201.0).exceeds(200.0) is True


def test_exceeds_false_equal():
    assert Money(200.0).exceeds(200.0) is False


def test_exceeds_false_below():
    assert Money(50.0).exceeds(200.0) is False


def test_str_format():
    assert str(Money(1500.0)) == "$1,500.00 USD"
