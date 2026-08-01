from dataclasses import dataclass, field
from enum import Enum
from time import time_ns
from typing import Optional


class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"


@dataclass
class Order:
    order_id: int
    side: Side
    order_type: OrderType
    quantity: int
    price: Optional[float] = None
    timestamp: int = field(default_factory=time_ns)

    remaining_quantity: int = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.side, Side):
            raise TypeError("side must be a Side enum")

        if not isinstance(self.order_type, OrderType):
            raise TypeError("order_type must be an OrderType enum")

        if self.quantity <= 0:
            raise ValueError("quantity must be greater than zero")

        if self.order_type is OrderType.LIMIT:
            if self.price is None:
                raise ValueError("limit orders must have a price")

            if self.price <= 0:
                raise ValueError("price must be greater than zero")

        if self.order_type is OrderType.MARKET and self.price is not None:
            raise ValueError("market orders must not have a price")

        self.remaining_quantity = self.quantity

    @property
    def is_filled(self) -> bool:
        return self.remaining_quantity == 0

@dataclass
class Trade:
    trade_id: int
    price: float
    quantity: int
    buy_order_id: int
    sell_order_id: int
    timestamp: int = field(default_factory=time_ns)

    def __post_init__(self) -> None:
        if self.price <= 0:
            raise ValueError("trade price must be greater than zero")

        if self.quantity <= 0:
            raise ValueError("trade quantity must be greater than zero")