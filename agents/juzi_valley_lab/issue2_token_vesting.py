from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import List


@dataclass(frozen=True)
class VestingEvent:
    beneficiary: str
    unlock_at: datetime
    amount: Decimal


def build_vesting_schedule(
    beneficiary: str,
    total_amount: Decimal,
    start_at: datetime,
    cliff_days: int,
    periods: int,
    period_days: int,
) -> List[VestingEvent]:
    if periods <= 0:
        raise ValueError("periods must be > 0")
    if total_amount <= 0:
        raise ValueError("total_amount must be > 0")
    if cliff_days < 0 or period_days <= 0:
        raise ValueError("invalid time parameters")

    base = start_at.astimezone(timezone.utc)
    cliff_start = base + timedelta(days=cliff_days)
    per_amount = (total_amount / Decimal(periods)).quantize(Decimal("0.00000001"))

    out: List[VestingEvent] = []
    for i in range(periods):
        unlock_at = cliff_start + timedelta(days=period_days * (i + 1))
        out.append(VestingEvent(beneficiary=beneficiary, unlock_at=unlock_at, amount=per_amount))
    return out


def schedule_total(events: List[VestingEvent]) -> Decimal:
    return sum((e.amount for e in events), Decimal("0"))


if __name__ == "__main__":
    demo = build_vesting_schedule(
        beneficiary="0xbeneficiary",
        total_amount=Decimal("1200000"),
        start_at=datetime.now(timezone.utc),
        cliff_days=30,
        periods=12,
        period_days=30,
    )
    print(f"events={len(demo)} total={schedule_total(demo)}")
