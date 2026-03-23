from app.infrastructure.repositories.mock_order_repository import MockOrderRepository


def test_find_existing_order():
    repo = MockOrderRepository()
    order = repo.find_by_id("ORD-1001")
    assert order is not None
    assert order.order_id == "ORD-1001"


def test_find_nonexistent_order():
    repo = MockOrderRepository()
    assert repo.find_by_id("ORD-0000") is None


def test_order_has_valid_amount():
    repo = MockOrderRepository()
    order = repo.find_by_id("ORD-1002")
    assert order.amount.amount == 350.0
