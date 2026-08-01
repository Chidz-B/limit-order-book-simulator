# Limit Order Book and Matching Engine Simulator

This project contains a simplified limit order book and matching engine written in Python. The project models how buy and sell orders interact under price-time priority, supports limit and market orders, records executions, and simulates basic random order flow.

The project was built to explore market microstructure concepts relevant to quantitative trading and electronic markets.

## Features

* Limit buy and limit sell orders
* Market buy and market sell orders
* Price-time priority
* Partial and complete order fills
* Multiple bid and ask price levels
* Best bid and best ask tracking
* Bid-ask spread and mid-price calculation
* Executed trade records
* Reproducible random order-flow simulation
* Mid-price and spread visualisations
* Automated tests with `pytest`

## Market mechanics

### Limit orders

A limit order contains the worst price the trader is willing to accept.

* A limit buy executes at its limit price or lower.
* A limit sell executes at its limit price or higher.
* Any unfilled quantity can rest in the order book.

### Market orders

A market order attempts to execute immediately against the best available prices.

* A market buy consumes the lowest asks first.
* A market sell consumes the highest bids first.
* Any unfilled market-order quantity is cancelled rather than stored in the book.

### Price-time priority

Orders are prioritised in two stages:

1. The best price executes first.
2. Orders at the same price execute in arrival order.

For bids, the highest price takes priority. For asks, the lowest price takes priority.

Orders at each individual price level are stored in a FIFO queue meaning the orders placed first tale priority.

## Matching example

Suppose the ask side contains:

```text
£100.00 → 30 units
£100.20 → 40 units
£100.50 → 50 units
```

A market buy for 50 units executes:

```text
30 units at £100.00
20 units at £100.20
```

The first price level is completely removed, while 20 units remain at £100.20.

## Project structure

```text
limit-order-book-simulator/
│
├── README.md
├── pyproject.toml
├── .gitignore
│
├── src/
│   └── lob/
│       ├── __init__.py
│       ├── models.py
│       ├── order_book.py
│       ├── engine.py
│       ├── simulator.py
│       └── plotting.py
│
├── scripts/
│   └── run_simulation.py
│
├── tests/
│   ├── test_order_book.py
│   ├── test_engine.py
│   └── test_simulator.py
│
├── docs/
│   └── images/
│       ├── mid_price.png
│       └── spread.png
│
└── outputs/
```

## Architecture

```text
Random order generator
          │
          ▼
   MatchingEngine
          │
          ├── checks the opposite side
          ├── applies price-time priority
          ├── handles partial fills
          └── creates Trade records
          │
          ▼
      OrderBook
          │
          ├── bid price levels
          ├── ask price levels
          ├── best bid and ask
          ├── spread
          └── mid-price
```

The main components are separated by responsibility:

* `models.py` defines orders, trades, sides, and order types.
* `order_book.py` stores resting limit orders.
* `engine.py` performs matching and records executions.
* `simulator.py` generates reproducible random order flow.
* `plotting.py` creates market-statistic charts.
* `tests/` validates book behaviour and matching rules.

## Installation

Clone the repository and enter the project folder:

```bash
git clone <repository-url>
cd limit-order-book-simulator
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the package and development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Running the simulation

Run:

```bash
python scripts/run_simulation.py
```

The script:

1. Seeds the book with initial bid and ask liquidity.
2. Generates random limit and market orders.
3. Processes each order through the matching engine.
4. Records executed trades.
5. Tracks the spread and mid-price.
6. Saves the resulting charts.

The terminal output includes:

* Number of submitted orders
* Number of executed trades
* Final best bid
* Final best ask
* Final spread
* Final mid-price
* The five most recent trades

## Visualisations

### Simulated mid-price

The mid-price is calculated as:

```text
mid-price = (best bid + best ask) / 2
```

It changes whenever the best bid or best ask changes.

![Simulated mid-price](docs/images/mid_price.png)

### Simulated bid-ask spread

The spread is calculated as:

```text
spread = best ask - best bid
```

![Simulated bid-ask spread](docs/images/spread.png)

## Testing

Run the complete test suite with:

```bash
pytest -v
```

The tests cover:

* Empty-book behaviour
* Best bid and best ask selection
* Spread and mid-price calculations
* Price priority
* FIFO priority at equal prices
* Crossing and non-crossing limit orders
* Partial and complete fills
* Market-order remainder cancellation
* Reproducible random order flow
* Simulation snapshot recording

## Design decisions

### Resting-order execution price

Trades execute at the resting order’s price.

For example, if an ask at £100 is already in the book and an incoming limit buy is willing to pay up to £101, the trade executes at £100.

### Market-order remainder

Unfilled market-order quantity is cancelled. Market orders do not have a limit price at which they can rest in the book.

### Book representation

Bid and ask price levels are represented using dictionaries. Each price level contains a `deque`, which maintains FIFO ordering for orders submitted at the same price.

## Limitations

This is an educational simulator rather than a production exchange system.

It currently excludes:

* Order cancellation and amendment
* Multiple financial instruments
* Exchange latency
* Hidden and iceberg orders
* Fees and rebates
* Real historical order-book data
* Persistent storage
* Concurrency and networking
* Advanced order types

The random order-flow model is intentionally simple and is not calibrated to a real financial market.

## Possible extensions

* Add cancellation and order-amendment support
* Track volume available at each price level
* Plot final order-book depth
* Add maker and taker fees
* Calculate volume-weighted execution prices
* Add order-flow imbalance statistics
* Implement the microprice
* Benchmark matching-engine performance
* Replay historical level-two market data
* Compare different order-flow assumptions

## Technologies

* Python
* Object-oriented programming
* `dataclasses`
* `deque`
* Matplotlib
* pytest
* Git and GitHub
