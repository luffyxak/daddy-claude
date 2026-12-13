from dataclasses import dataclass


@dataclass
class Order:
    order_id: str
    total_cents: int


def refundable_amount(order: Order, requested_cents: int) -> int:
    if requested_cents > order.total_cents:
        raise ValueError("refund exceeds the original charge")
    return requested_cents
