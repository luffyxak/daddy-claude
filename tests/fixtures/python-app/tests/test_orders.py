import pytest

from shop.orders import Order, refundable_amount


def test_refund_rejects_amount_above_total():
    with pytest.raises(ValueError):
        refundable_amount(Order("o1", 500), 600)
