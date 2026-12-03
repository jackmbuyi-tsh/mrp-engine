import pytest
from pydantic import ValidationError

from mrp.__main__ import bicycle
from mrp.model import BomLine, Demand, Item, Problem
from mrp.planner import BomCycle, low_level_codes, run


def orders(plan, item):
    return [(o.release_week, o.receipt_week, o.qty) for o in plan.orders if o.item == item]


def test_low_level_codes_follow_deepest_use():
    p = Problem(horizon=4, items=(Item(code="A", lead_time=0, make=True), Item(code="B", lead_time=0, make=True),
                                  Item(code="C", lead_time=0)),
                bom=(BomLine(parent="A", child="B", qty_per=1), BomLine(parent="B", child="C", qty_per=1),
                     BomLine(parent="A", child="C", qty_per=1)))
    assert low_level_codes(p) == {"A": 0, "B": 1, "C": 2}


def test_bom_cycle_is_detected():
    p = Problem(horizon=2, items=(Item(code="A", lead_time=0, make=True), Item(code="B", lead_time=0, make=True)),
                bom=(BomLine(parent="A", child="B", qty_per=1), BomLine(parent="B", child="A", qty_per=1)))
    with pytest.raises(BomCycle):
        run(p)


def test_bicycle_explosion_hand_calculation():
    plan = run(bicycle())
    # Bikes: 10 in wk5, 15 in wk7 -> released one week earlier.
    assert orders(plan, "BIKE") == [(4, 5, 10), (6, 7, 15)]
    # Frames needed wk4 (10) and wk6 (15); 5 on hand -> order 5 then 15, released 2 weeks earlier.
    assert orders(plan, "FRAME") == [(2, 4, 5), (4, 6, 15)]
    # Wheels: 2 per bike, no stock.
    assert orders(plan, "WHEEL") == [(3, 4, 20), (5, 6, 30)]
    # Tubes: 3 per frame -> 15 in wk2 (20 on hand, 5 left), 45 in wk4 -> order 40.
    assert orders(plan, "TUBE") == [(3, 4, 40)]
    # Spokes: 32 per wheel -> 640 in wk3 (100 on hand -> 540), 960 in wk5.
    assert orders(plan, "SPOKE") == [(1, 3, 540), (3, 5, 960)]
    # Rims: 3-week lead time, first wheel order released wk3 -> rim release wk0.
    assert orders(plan, "RIM") == [(0, 3, 20), (2, 5, 30)]


def test_projected_stock_never_negative():
    plan = run(bicycle())
    assert all(v >= 0 for ip in plan.items.values() for v in ip.projected)


def test_orders_too_late_are_flagged_past_due():
    p = Problem(horizon=3, items=(Item(code="X", lead_time=4),), demand=(Demand(id="D", item="X", week=1, qty=5),))
    (o,) = run(p).orders
    assert o.past_due and o.release_week == -3


def test_model_validation():
    with pytest.raises(ValidationError):
        Problem(horizon=2, items=(Item(code="A", lead_time=0),), demand=(Demand(id="D", item="A", week=5, qty=1),))
    with pytest.raises(ValidationError):
        Problem(horizon=2, items=(Item(code="A", lead_time=0),), bom=(BomLine(parent="A", child="Z", qty_per=1),))


@pytest.mark.xfail(strict=True, reason="Planned work: safety stock. Projected stock should never fall below it.")
def test_safety_stock_is_maintained():
    p = Problem(horizon=4, items=(Item(code="X", lead_time=1, on_hand=10, safety_stock=5),),
                demand=(Demand(id="D1", item="X", week=1, qty=8), Demand(id="D2", item="X", week=3, qty=4)))
    plan = run(p)
    assert min(plan.items["X"].projected) >= 5
