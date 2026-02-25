from __future__ import annotations

import hashlib
from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, List, Tuple


@dataclass(frozen=True)
class Allocation:
    wallet: str
    amount: Decimal


def normalize_allocations(rows: Iterable[Allocation]) -> List[Allocation]:
    merged = {}
    for row in rows:
        key = row.wallet.lower().strip()
        if not key:
            raise ValueError("wallet is empty")
        if row.amount <= 0:
            raise ValueError("amount must be positive")
        merged[key] = merged.get(key, Decimal("0")) + row.amount
    return [Allocation(wallet=k, amount=v.quantize(Decimal("0.00000001"))) for k, v in sorted(merged.items())]


def _leaf(wallet: str, amount: Decimal) -> bytes:
    payload = f"{wallet}:{amount.normalize()}".encode("utf-8")
    return hashlib.sha256(payload).digest()


def merkle_root(rows: Iterable[Allocation]) -> Tuple[str, int]:
    nodes = [_leaf(a.wallet.lower().strip(), a.amount) for a in normalize_allocations(rows)]
    if not nodes:
        return "", 0

    depth = 0
    while len(nodes) > 1:
        depth += 1
        nxt = []
        for i in range(0, len(nodes), 2):
            left = nodes[i]
            right = nodes[i + 1] if i + 1 < len(nodes) else left
            nxt.append(hashlib.sha256(left + right).digest())
        nodes = nxt
    return nodes[0].hex(), depth


if __name__ == "__main__":
    root, depth = merkle_root([
        Allocation("0xaaa", Decimal("100")),
        Allocation("0xbbb", Decimal("50")),
        Allocation("0xaaa", Decimal("25")),
    ])
    print(f"root={root} depth={depth}")
