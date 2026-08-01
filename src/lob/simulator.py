from random import Random
from typing import List, Optional

from lob.engine import MatchingEngine
from lob.models import Order, OrderType, Side


class MarketSimulator:
    """Generates basic random order flow for one simulated asset."""

    def __init__(
        self,
        engine: Optional[MatchingEngine] = None,
        seed: int = 42,
        starting_price: float = 100.00,
        tick_size: float = 0.10,
        market_order_probability: float = 0.30,
    ) -> None:
        if starting_price <= 0:
            raise ValueError("starting_price must be greater than zero")

        if tick_size <= 0:
            raise ValueError("tick_size must be greater than zero")

        if not 0 <= market_order_probability <= 1:
            raise ValueError(
                "market_order_probability must be between zero and one"
            )

        if engine is None:
            engine = MatchingEngine()

        self.engine = engine
        self.random = Random(seed)

        self.starting_price = starting_price
        self.tick_size = tick_size
        self.market_order_probability = market_order_probability

        self.next_order_id = 1

        self.submitted_orders: List[Order] = []
        self.event_numbers: List[int] = []
        self.mid_prices: List[Optional[float]] = []
        self.spreads: List[Optional[float]] = []

    def seed_order_book(
        self,
        levels: int = 3,
        quantity_per_level: int = 100,
    ) -> None:
        """Add initial buy and sell liquidity around the starting price."""

        if levels <= 0:
            raise ValueError("levels must be greater than zero")

        if quantity_per_level <= 0:
            raise ValueError("quantity_per_level must be greater than zero")

        for level in range(1, levels + 1):
            bid_price = round(
                self.starting_price - level * self.tick_size,
                2,
            )

            ask_price = round(
                self.starting_price + level * self.tick_size,
                2,
            )

            buy_order = self._create_order(
                side=Side.BUY,
                order_type=OrderType.LIMIT,
                quantity=quantity_per_level,
                price=bid_price,
            )

            sell_order = self._create_order(
                side=Side.SELL,
                order_type=OrderType.LIMIT,
                quantity=quantity_per_level,
                price=ask_price,
            )

            self.engine.process_order(buy_order)
            self.engine.process_order(sell_order)

            self.submitted_orders.append(buy_order)
            self.submitted_orders.append(sell_order)

    def generate_order(self) -> Order:
        """Generate one random market or limit order."""

        side = self.random.choice([Side.BUY, Side.SELL])

        quantity = self.random.choice(
            [10, 20, 30, 40, 50]
        )

        make_market_order = (
            self.random.random() < self.market_order_probability
        )

        if make_market_order:
            return self._create_order(
                side=side,
                order_type=OrderType.MARKET,
                quantity=quantity,
            )

        reference_price = self._get_reference_price()
        offset_in_ticks = self.random.randint(1, 5)

        if side is Side.BUY:
            price = reference_price - offset_in_ticks * self.tick_size
        else:
            price = reference_price + offset_in_ticks * self.tick_size

        price = round(price, 2)

        return self._create_order(
            side=side,
            order_type=OrderType.LIMIT,
            quantity=quantity,
            price=price,
        )

    def run(self, number_of_events: int) -> None:
        """Generate and process a chosen number of random orders."""

        if number_of_events <= 0:
            raise ValueError("number_of_events must be greater than zero")

        for event_number in range(1, number_of_events + 1):
            order = self.generate_order()

            self.engine.process_order(order)
            self.submitted_orders.append(order)

            self._record_snapshot(event_number)

    def _create_order(
        self,
        side: Side,
        order_type: OrderType,
        quantity: int,
        price: Optional[float] = None,
    ) -> Order:
        """Create an order with a unique order ID."""

        order = Order(
            order_id=self.next_order_id,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        self.next_order_id += 1

        return order

    def _get_reference_price(self) -> float:
        """Return a price around which new limit orders are generated."""

        order_book = self.engine.order_book

        if order_book.mid_price is not None:
            return order_book.mid_price

        if order_book.best_bid is not None:
            return order_book.best_bid

        if order_book.best_ask is not None:
            return order_book.best_ask

        return self.starting_price

    def _record_snapshot(self, event_number: int) -> None:
        """Record order-book statistics after an event."""

        order_book = self.engine.order_book

        self.event_numbers.append(event_number)
        self.mid_prices.append(order_book.mid_price)
        self.spreads.append(order_book.spread)