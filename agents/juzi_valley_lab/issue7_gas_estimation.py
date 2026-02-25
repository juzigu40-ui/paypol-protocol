from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, List


@dataclass(frozen=True)
class GasQuote:
    chain: str
    base_fee_gwei: Decimal
    priority_fee_gwei: Decimal
    gas_limit: int
    native_price_usd: Decimal

    def native_cost(self) -> Decimal:
        total_gwei = (self.base_fee_gwei + self.priority_fee_gwei) * Decimal(self.gas_limit)
        return (total_gwei / Decimal("1000000000")).quantize(Decimal("0.00000001"))

    def usd_cost(self) -> Decimal:
        return (self.native_cost() * self.native_price_usd).quantize(Decimal("0.0001"))


def rank_routes(quotes: List[GasQuote]) -> List[GasQuote]:
    return sorted(quotes, key=lambda q: q.usd_cost())


def cheapest_chain(quotes: List[GasQuote]) -> str:
    ordered = rank_routes(quotes)
    return ordered[0].chain if ordered else ""


def quote_table(quotes: List[GasQuote]) -> Dict[str, Decimal]:
    return {q.chain: q.usd_cost() for q in quotes}


if __name__ == "__main__":
    sample = [
        GasQuote("ethereum", Decimal("22"), Decimal("2"), 230000, Decimal("3200")),
        GasQuote("base", Decimal("0.12"), Decimal("0.03"), 230000, Decimal("3200")),
        GasQuote("arbitrum", Decimal("0.25"), Decimal("0.02"), 230000, Decimal("3200")),
    ]
    print(f"cheapest={cheapest_chain(sample)} costs={quote_table(sample)}")
