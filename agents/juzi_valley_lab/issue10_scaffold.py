from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, List


@dataclass(frozen=True)
class Position:
    symbol: str
    quantity: Decimal
    price_usd: Decimal


@dataclass(frozen=True)
class RebalanceAction:
    symbol: str
    side: str
    quantity: Decimal


def portfolio_weights(positions: List[Position]) -> Dict[str, Decimal]:
    total = sum((p.quantity * p.price_usd for p in positions), Decimal("0"))
    if total <= 0:
        return {}
    return {
        p.symbol: ((p.quantity * p.price_usd) / total).quantize(Decimal("0.0001"))
        for p in positions
    }


def suggest_rebalance(positions: List[Position], targets: Dict[str, Decimal], tolerance: Decimal = Decimal("0.01")) -> List[RebalanceAction]:
    """
    Offline generic scaffold for Issue #10 until exact online spec is synced.
    Uses simple proportional drift detection and returns high-level buy/sell intents.
    """
    weights = portfolio_weights(positions)
    actions: List[RebalanceAction] = []
    for symbol, target in targets.items():
        current = weights.get(symbol, Decimal("0"))
        drift = current - target
        if abs(drift) < tolerance:
            continue
        side = "SELL" if drift > 0 else "BUY"
        actions.append(RebalanceAction(symbol=symbol, side=side, quantity=abs(drift).quantize(Decimal("0.0001"))))
    return actions


if __name__ == "__main__":
    demo_positions = [
        Position("USDC", Decimal("12000"), Decimal("1")),
        Position("ETH", Decimal("2.3"), Decimal("3200")),
    ]
    demo_targets = {"USDC": Decimal("0.50"), "ETH": Decimal("0.50")}
    print("actions=", suggest_rebalance(demo_positions, demo_targets))
