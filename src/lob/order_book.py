from collections import deque
from typing import Deque, Dict, Optional

from lob.models import Order, OrderType, Side


class OrderBook:
    """Stores resting limit orders using price-time priority."""

    def __init__(self) -> None:
        self.bids: Dict[float, Deque[Order]] = {}
        self.asks: Dict[float, Deque[Order]] = {}

    def add_order(self, order: Order) -> None:
        """Add an unmatched limit order to the appropriate side."""

        if order.order_type is not OrderType.LIMIT:
            raise ValueError("only limit orders can rest in the order book")

        if order.price is None:
            raise ValueError("resting orders must have a price")

        if order.is_filled:
            raise ValueError("a filled order cannot be added to the book")

        if order.side is Side.BUY:
            book_side = self.bids
        else:
            book_side = self.asks

        if order.price not in book_side:
            book_side[order.price] = deque()

        book_side[order.price].append(order)

    @property
    def best_bid(self) -> Optional[float]:
        """Return the highest resting buy price."""

        if not self.bids:
            return None

        return max(self.bids)

    @property
    def best_ask(self) -> Optional[float]:
        """Return the lowest resting sell price."""

        if not self.asks:
            return None

        return min(self.asks)

    @property
    def spread(self) -> Optional[float]:
        """Return the difference between best ask and best bid."""

        if self.best_bid is None or self.best_ask is None:
            return None

        return self.best_ask - self.best_bid

    @property
    def mid_price(self) -> Optional[float]:
        """Return the midpoint between best bid and best ask."""

        if self.best_bid is None or self.best_ask is None:
            return None

        return (self.best_bid + self.best_ask) / 2

    def get_best_bid_order(self) -> Optional[Order]:
        """Return the oldest order at the highest bid price."""

        if self.best_bid is None:
            return None

        return self.bids[self.best_bid][0]

    def get_best_ask_order(self) -> Optional[Order]:
        """Return the oldest order at the lowest ask price."""

        if self.best_ask is None:
            return None

        return self.asks[self.best_ask][0]

    def remove_filled_order(self, order: Order) -> None:
        """Remove a filled order and delete its price level if empty."""

        if not order.is_filled:
            raise ValueError("only filled orders can be removed")

        if order.price is None:
            raise ValueError("resting orders must have a price")

        if order.side is Side.BUY:
            book_side = self.bids
        else:
            book_side = self.asks

        if order.price not in book_side:
            raise ValueError("order price level does not exist")

        price_level = book_side[order.price]

        if not price_level:
            raise ValueError("order price level is empty")

        if price_level[0] is not order:
            raise ValueError("order is not first in its price-level queue")

        price_level.popleft()

        if not price_level:
            del book_side[order.price]