from lob.engine import MatchingEngine
from lob.models import Order, OrderType, Side


def test_market_buy_partially_fills_resting_sell_order() -> None:
    engine = MatchingEngine()

    sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=50,
        price=100.00,
    )

    engine.process_order(sell_order)

    buy_order = Order(
        order_id=2,
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=30,
    )

    trades = engine.process_order(buy_order)

    assert len(trades) == 1
    assert trades[0].price == 100.00
    assert trades[0].quantity == 30

    assert buy_order.remaining_quantity == 0
    assert sell_order.remaining_quantity == 20

    assert engine.order_book.best_ask == 100.00
    assert engine.order_book.get_best_ask_order() is sell_order


def test_market_buy_completely_fills_resting_sell_order() -> None:
    engine = MatchingEngine()

    sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    engine.process_order(sell_order)

    buy_order = Order(
        order_id=2,
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=30,
    )

    trades = engine.process_order(buy_order)

    assert len(trades) == 1
    assert trades[0].quantity == 30

    assert sell_order.is_filled
    assert buy_order.is_filled

    assert engine.order_book.best_ask is None
    assert engine.order_book.asks == {}

def test_orders_at_same_price_follow_time_priority() -> None:
    engine = MatchingEngine()

    first_sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    second_sell_order = Order(
        order_id=2,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    engine.process_order(first_sell_order)
    engine.process_order(second_sell_order)

    market_buy = Order(
        order_id=3,
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=40,
    )

    trades = engine.process_order(market_buy)

    assert len(trades) == 2

    assert trades[0].sell_order_id == 1
    assert trades[0].quantity == 30

    assert trades[1].sell_order_id == 2
    assert trades[1].quantity == 10

    assert first_sell_order.is_filled
    assert second_sell_order.remaining_quantity == 20

    assert engine.order_book.get_best_ask_order() is second_sell_order

def test_better_price_executes_before_earlier_worse_price() -> None:
    engine = MatchingEngine()

    earlier_sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=101.00,
    )

    later_sell_order = Order(
        order_id=2,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    engine.process_order(earlier_sell_order)
    engine.process_order(later_sell_order)

    market_buy = Order(
        order_id=3,
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=40,
    )

    trades = engine.process_order(market_buy)

    assert len(trades) == 2

    assert trades[0].sell_order_id == 2
    assert trades[0].price == 100.00
    assert trades[0].quantity == 30

    assert trades[1].sell_order_id == 1
    assert trades[1].price == 101.00
    assert trades[1].quantity == 10

    assert later_sell_order.is_filled
    assert earlier_sell_order.remaining_quantity == 20

    assert engine.order_book.best_ask == 101.00

def test_non_crossing_limit_orders_rest_in_book() -> None:
    engine = MatchingEngine()

    sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=101.00,
    )

    buy_order = Order(
        order_id=2,
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=20,
        price=100.00,
    )

    sell_trades = engine.process_order(sell_order)
    buy_trades = engine.process_order(buy_order)

    assert sell_trades == []
    assert buy_trades == []

    assert engine.order_book.best_bid == 100.00
    assert engine.order_book.best_ask == 101.00
    assert engine.order_book.spread == 1.00
    assert engine.order_book.mid_price == 100.50

    assert buy_order.remaining_quantity == 20
    assert sell_order.remaining_quantity == 30

def test_crossing_limit_buy_executes_against_resting_sell() -> None:
    engine = MatchingEngine()

    sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    engine.process_order(sell_order)

    buy_order = Order(
        order_id=2,
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=20,
        price=101.00,
    )

    trades = engine.process_order(buy_order)

    assert len(trades) == 1
    assert trades[0].price == 100.00
    assert trades[0].quantity == 20

    assert buy_order.is_filled
    assert sell_order.remaining_quantity == 10

    assert engine.order_book.best_ask == 100.00
    assert engine.order_book.best_bid is None

def test_unfilled_market_order_does_not_rest_in_book() -> None:
    engine = MatchingEngine()

    sell_order = Order(
        order_id=1,
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=30,
        price=100.00,
    )

    engine.process_order(sell_order)

    market_buy = Order(
        order_id=2,
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=50,
    )

    trades = engine.process_order(market_buy)

    assert len(trades) == 1
    assert trades[0].price == 100.00
    assert trades[0].quantity == 30

    assert sell_order.is_filled
    assert market_buy.remaining_quantity == 20
    assert not market_buy.is_filled

    assert engine.order_book.best_ask is None
    assert engine.order_book.best_bid is None

    assert engine.order_book.bids == {}
    assert engine.order_book.asks == {}