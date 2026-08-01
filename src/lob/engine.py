from typing import List, Optional

from lob.models import Order, OrderType, Side, Trade
from lob.order_book import OrderBook


class MatchingEngine:
    """Processes incoming orders and matches them against the order book."""

    def __init__(self, order_book: Optional[OrderBook] = None) -> None:
        if order_book is None:
            order_book = OrderBook()

        self.order_book = order_book
        self.trades: List[Trade] = []
        self.next_trade_id = 1

    def process_order(self, order: Order) -> List[Trade]:
        """Process an incoming order and return the trades it creates."""

        new_trades: List[Trade] = []

        while not order.is_filled:
            resting_order = self._get_best_opposite_order(order)

            if resting_order is None:
                break

            if not self._can_match(order, resting_order):
                break

            trade = self._execute_trade(order, resting_order)

            new_trades.append(trade)
            self.trades.append(trade)

            if resting_order.is_filled:
                self.order_book.remove_filled_order(resting_order)

        if order.order_type is OrderType.LIMIT and not order.is_filled:
            self.order_book.add_order(order)

        return new_trades

    def _get_best_opposite_order(self, incoming_order: Order) -> Optional[Order]:
        """Return the best resting order on the opposite side."""

        if incoming_order.side is Side.BUY:
            return self.order_book.get_best_ask_order()

        return self.order_book.get_best_bid_order()

    def _can_match(self, incoming_order: Order, resting_order: Order) -> bool:
        """Return whether the incoming order can trade with the resting order."""

        if incoming_order.order_type is OrderType.MARKET:
            return True

        if incoming_order.price is None or resting_order.price is None:
            return False

        if incoming_order.side is Side.BUY:
            return incoming_order.price >= resting_order.price

        return incoming_order.price <= resting_order.price

    def _execute_trade(
        self,
        incoming_order: Order,
        resting_order: Order,
    ) -> Trade:
        """Execute a trade between an incoming order and a resting order."""

        trade_quantity = min(
            incoming_order.remaining_quantity,
            resting_order.remaining_quantity,
        )

        if resting_order.price is None:
            raise ValueError("resting order must have a price")

        trade_price = resting_order.price

        incoming_order.remaining_quantity -= trade_quantity
        resting_order.remaining_quantity -= trade_quantity

        if incoming_order.side is Side.BUY:
            buy_order_id = incoming_order.order_id
            sell_order_id = resting_order.order_id
        else:
            buy_order_id = resting_order.order_id
            sell_order_id = incoming_order.order_id

        trade = Trade(
            trade_id=self.next_trade_id,
            price=trade_price,
            quantity=trade_quantity,
            buy_order_id=buy_order_id,
            sell_order_id=sell_order_id,
        )

        self.next_trade_id += 1

        return trade