"""MRP run.

Current version:
  - low-level codes (an item is planned only after every parent that uses it)
  - BOM explosion and netting against on-hand stock, week by week
  - lot-for-lot planned orders, released `lead_time` weeks before they are needed
  - orders that would have to be released before week 0 are flagged as past due

Known gaps (planned work): safety stock is ignored (see the xfail test), no lot
sizing, no open purchase/work orders, no capacity limits, no pegging, and every
change re-plans everything.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from mrp.model import Problem


class BomCycle(ValueError):
    pass


@dataclass(frozen=True)
class PlannedOrder:
    item: str
    release_week: int  # can be negative: past due
    receipt_week: int
    qty: int

    @property
    def past_due(self) -> bool:
        return self.release_week < 0


@dataclass
class ItemPlan:
    item: str
    gross: list[int]
    receipts: list[int]
    projected: list[int]  # on hand at the end of each week


@dataclass
class Plan:
    orders: list[PlannedOrder] = field(default_factory=list)
    items: dict[str, ItemPlan] = field(default_factory=dict)


def low_level_codes(problem: Problem) -> dict[str, int]:
    """Deepest level at which each item appears (end items are 0). Raises BomCycle."""
    children: dict[str, list[str]] = defaultdict(list)
    for b in problem.bom:
        children[b.parent].append(b.child)
    level = {i.code: 0 for i in problem.items}
    on_path: set[str] = set()

    # Plain depth-first walk of every path. Fine for the scaffold; it revisits
    # shared sub-assemblies, so large BOMs need a linear-time version (planned).
    def visit(code: str, depth: int, path: list[str]) -> None:
        if code in on_path:
            raise BomCycle(" -> ".join(path + [code]))
        level[code] = max(level[code], depth)
        on_path.add(code)
        for c in children[code]:
            visit(c, depth + 1, path + [code])
        on_path.remove(code)

    for i in problem.items:
        visit(i.code, 0, [])
    return level


def run(problem: Problem) -> Plan:
    llc = low_level_codes(problem)
    h = problem.horizon
    gross: dict[str, list[int]] = {i.code: [0] * h for i in problem.items}
    for d in problem.demand:
        gross[d.item][d.week] += d.qty
    children: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for b in problem.bom:
        children[b.parent].append((b.child, b.qty_per))

    plan = Plan()
    for item in sorted(problem.items, key=lambda i: (llc[i.code], i.code)):
        on_hand = item.on_hand
        receipts = [0] * h
        projected = [0] * h
        for w in range(h):
            need = gross[item.code][w]
            if on_hand < need:
                qty = need - on_hand
                receipts[w] = qty
                order = PlannedOrder(item.code, w - item.lead_time, w, qty)
                plan.orders.append(order)
                if item.make:
                    for child, per in children[item.code]:
                        week = max(0, order.release_week)
                        gross[child][week] += qty * per
                on_hand += qty
            on_hand -= need
            projected[w] = on_hand
        plan.items[item.code] = ItemPlan(item.code, gross[item.code], receipts, projected)
    return plan
