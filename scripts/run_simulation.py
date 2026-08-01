from lob.plotting import plot_mid_price, plot_spread
from lob.simulator import MarketSimulator


def main() -> None:
    simulator = MarketSimulator(
        seed=42,
        starting_price=100.00,
        tick_size=0.10,
        market_order_probability=0.30,
    )

    # Add initial liquidity on both sides of the order book.
    simulator.seed_order_book(
        levels=3,
        quantity_per_level=100,
    )

    # Generate and process random orders.
    simulator.run(number_of_events=100)

    # Create and save the charts.
    plot_mid_price(
        event_numbers=simulator.event_numbers,
        mid_prices=simulator.mid_prices,
        output_path="outputs/mid_price.png",
    )

    plot_spread(
        event_numbers=simulator.event_numbers,
        spreads=simulator.spreads,
        output_path="outputs/spread.png",
    )

    order_book = simulator.engine.order_book

    print("Simulation complete")
    print("-------------------")
    print(f"Orders submitted: {len(simulator.submitted_orders)}")
    print(f"Trades executed: {len(simulator.engine.trades)}")
    print(f"Best bid: {order_book.best_bid}")
    print(f"Best ask: {order_book.best_ask}")
    print(f"Spread: {order_book.spread}")
    print(f"Mid-price: {order_book.mid_price}")
    print("Mid-price chart: outputs/mid_price.png")
    print("Spread chart: outputs/spread.png")

    print("\nLast five trades")
    print("----------------")

    for trade in simulator.engine.trades[-5:]:
        print(
            f"Trade {trade.trade_id}: "
            f"{trade.quantity} units at £{trade.price:.2f} "
            f"(buy order {trade.buy_order_id}, "
            f"sell order {trade.sell_order_id})"
        )


if __name__ == "__main__":
    main()