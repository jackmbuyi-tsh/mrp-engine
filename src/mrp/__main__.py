"""`python -m mrp demo`: plan a small bicycle example and print planned orders."""

import argparse

from mrp.model import BomLine, Demand, Item, Problem
from mrp.planner import run


def bicycle() -> Problem:
    return Problem(
        horizon=8,
        items=(
            Item(code="BIKE", lead_time=1, make=True),
            Item(code="FRAME", lead_time=2, make=True, on_hand=5),
            Item(code="WHEEL", lead_time=1, make=True),
            Item(code="TUBE", lead_time=1, on_hand=20),
            Item(code="SPOKE", lead_time=2, on_hand=100),
            Item(code="RIM", lead_time=3),
        ),
        bom=(
            BomLine(parent="BIKE", child="FRAME", qty_per=1),
            BomLine(parent="BIKE", child="WHEEL", qty_per=2),
            BomLine(parent="FRAME", child="TUBE", qty_per=3),
            BomLine(parent="WHEEL", child="RIM", qty_per=1),
            BomLine(parent="WHEEL", child="SPOKE", qty_per=32),
        ),
        demand=(Demand(id="SO-1", item="BIKE", week=5, qty=10), Demand(id="SO-2", item="BIKE", week=7, qty=15)),
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog="mrp")
    parser.add_argument("command", choices=["demo"])
    parser.parse_args()
    plan = run(bicycle())
    for o in sorted(plan.orders, key=lambda o: (o.release_week, o.item)):
        flag = "  PAST DUE" if o.past_due else ""
        print(f"release wk {o.release_week:>2}  receive wk {o.receipt_week:>2}  {o.item:<6} x {o.qty}{flag}")


if __name__ == "__main__":
    main()
