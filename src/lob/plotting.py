from pathlib import Path
from typing import List, Optional, Tuple

import matplotlib.pyplot as plt


def _remove_missing_values(
    event_numbers: List[int],
    values: List[Optional[float]],
) -> Tuple[List[int], List[float]]:
    """Remove snapshots where the requested metric is unavailable."""

    valid_events: List[int] = []
    valid_values: List[float] = []

    for event_number, value in zip(event_numbers, values):
        if value is not None:
            valid_events.append(event_number)
            valid_values.append(value)

    return valid_events, valid_values


def plot_mid_price(
    event_numbers: List[int],
    mid_prices: List[Optional[float]],
    output_path: str = "outputs/mid_price.png",
) -> None:
    """Plot and save the simulated mid-price over time."""

    valid_events, valid_mid_prices = _remove_missing_values(
        event_numbers,
        mid_prices,
    )

    if not valid_mid_prices:
        raise ValueError("no valid mid-price observations to plot")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 5))
    plt.plot(valid_events, valid_mid_prices)
    plt.xlabel("Order event")
    plt.ylabel("Mid-price")
    plt.title("Simulated Mid-Price")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def plot_spread(
    event_numbers: List[int],
    spreads: List[Optional[float]],
    output_path: str = "outputs/spread.png",
) -> None:
    """Plot and save the simulated bid-ask spread over time."""

    valid_events, valid_spreads = _remove_missing_values(
        event_numbers,
        spreads,
    )

    if not valid_spreads:
        raise ValueError("no valid spread observations to plot")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 5))
    plt.plot(valid_events, valid_spreads)
    plt.xlabel("Order event")
    plt.ylabel("Bid-ask spread")
    plt.title("Simulated Bid-Ask Spread")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()