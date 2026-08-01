from lob.models import Order, OrderType, Side
from lob.order_book import OrderBook


def test_empty_order_book_has_no_market_prices() -> None:
    book = OrderBook()

    assert book.best_bid is None
    assert book.best_ask is None
    assert book.spread is None
    assert book.mid_price is None


def test_best_prices_spread_and_mid_price() -> None:
    book = OrderBook()

    book.add_order(
        Order(
            order_id=1,
            side=Side.BUY,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=99.50,
        )
    )

    book.add_order(
        Order(
            order_id=2,
            side=Side.BUY,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=100.00,
        )
    )

    book.add_order(
        Order(
            order_id=3,
            side=Side.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=100.50,
        )
    )

    book.add_order(
        Order(
            order_id=4,
            side=Side.SELL,
            order_type=OrderType.LIMIT,
            quantity=50,
            price=101.00,
        )
    )

    assert book.best_bid == 100.00
    assert book.best_ask == 100.50
    assert book.spread == 0.50
    assert book.mid_price == 100.25


def test_same_price_orders_keep_time_priority() -> None:
    book = OrderBook()

    first_order = Order(
        order_id=1,
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=50,
        price=100.00,
    )

    second_order = Order(
        order_id=2,
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    book.add_order(first_order)
    book.add_order(second_order)

    assert book.get_best_bid_order() is first_order

    first_order.remaining_quantity = 0
    book.remove_filled_order(first_order)

    assert book.get_best_bid_order() is second_order


def test_market_order_cannot_rest_in_book() -> None:
    book = OrderBook()

    market_order = Order(
        order_id=1,
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=50,
    )

    try:
        book.add_order(market_order)
    except ValueError as error:
        assert str(error) == "only limit orders can rest in the order book"
    else:
        raise AssertionError("expected a ValueError")