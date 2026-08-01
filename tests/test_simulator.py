from lob.models import OrderType, Side
from lob.simulator import MarketSimulator
import pytest

def test_seed_order_book_adds_expected_price_levels() -> None:
    simulator = MarketSimulator(
        seed=42,
        starting_price=100.00,
        tick_size=0.10,
    )

    simulator.seed_order_book(
        levels=3,
        quantity_per_level=100,
    )

    book = simulator.engine.order_book

    assert book.best_bid == pytest.approx(99.90)
    assert book.best_ask == pytest.approx(100.10)
    assert book.spread == pytest.approx(0.20)
    assert book.mid_price == pytest.approx(100.00)

    assert len(simulator.submitted_orders) == 6


def test_simulation_records_one_snapshot_per_event() -> None:
    simulator = MarketSimulator(seed=42)

    simulator.seed_order_book(
        levels=3,
        quantity_per_level=100,
    )

    simulator.run(number_of_events=50)

    assert len(simulator.event_numbers) == 50
    assert len(simulator.mid_prices) == 50
    assert len(simulator.spreads) == 50

    assert simulator.event_numbers[0] == 1
    assert simulator.event_numbers[-1] == 50


def test_fixed_seed_produces_reproducible_order_flow() -> None:
    first_simulator = MarketSimulator(seed=42)
    second_simulator = MarketSimulator(seed=42)

    first_simulator.seed_order_book()
    second_simulator.seed_order_book()

    first_simulator.run(number_of_events=20)
    second_simulator.run(number_of_events=20)

    first_orders = [
        (
            order.side,
            order.order_type,
            order.quantity,
            order.price,
        )
        for order in first_simulator.submitted_orders
    ]

    second_orders = [
        (
            order.side,
            order.order_type,
            order.quantity,
            order.price,
        )
        for order in second_simulator.submitted_orders
    ]

    assert first_orders == second_orders


def test_generated_order_has_valid_fields() -> None:
    simulator = MarketSimulator(seed=42)

    simulator.seed_order_book()

    order = simulator.generate_order()

    assert order.side in (Side.BUY, Side.SELL)
    assert order.quantity > 0

    if order.order_type is OrderType.LIMIT:
        assert order.price is not None
        assert order.price > 0
    else:
        assert order.order_type is OrderType.MARKET
        assert order.price is None