from app.domain.services.refund_policy import RefundPolicy
from app.domain.value_objects.money import Money


def test_requires_approval_above_threshold():
    assert RefundPolicy.requires_approval(Money(250.0)) is True


def test_no_approval_at_threshold():
    assert RefundPolicy.requires_approval(Money(200.0)) is False


def test_no_approval_below_threshold():
    assert RefundPolicy.requires_approval(Money(99.99)) is False


def test_generate_return_code_format():
    code = RefundPolicy.generate_return_code("ORD-1001")
    assert code.startswith("RET-")
    assert len(code) > 4


def test_generate_return_code_deterministic():
    a = RefundPolicy.generate_return_code("ORD-1001")
    b = RefundPolicy.generate_return_code("ORD-1001")
    assert a == b
