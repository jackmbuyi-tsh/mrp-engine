# mrp-engine

A material requirements planning engine: given customer orders and forecasts, it works out what to buy, what to make and when, across a multi-level bill of materials. When an ERP supply plan is wrong, factories either run out of parts or sit on stock nobody needs. The engine covers:
- **BOM explosion** through 10 levels, with a component used in several products netted correctly
- **lead times and lot sizing** (minimum order, multiples, fixed period quantities)
- **safety stock**, existing inventory, open purchase orders and work orders
- **capacity limits** per work center, pushing production earlier when a week is overloaded
- **pegging**: for every purchase, which customer order it ultimately serves
- **incremental re-planning**: when one order changes, recompute only what it affects

## The hard problem

Incremental re-planning that is provably equal to a full re-plan: after any demand change, recomputing only the affected items must give exactly the same plan and pegging as planning everything from scratch, fast enough for interactive use on 50,000 items.

## Targets

- a full plan for 50,000 items with 10-level BOMs in under 30 seconds on 4 cores
- an incremental re-plan after a demand change in under 2 seconds, exactly equal to a full re-plan
- no period ever ends below safety stock unless flagged as impossible
- pegging always adds up: every planned quantity is traced to the demand it serves

## Plan

1. Data model (items, BOMs, lead times, inventory, demand), low-level coding, basic netting and BOM explosion.
2. Lot sizing, safety stock, open supply, planned orders, pegging.
3. Capacity limits per work center and levelling.
4. Incremental re-planning, performance at 50,000 items, property-based tests comparing incremental and full planning on random changes.

## Stack

Python 3.12, NumPy, PostgreSQL for master data and plans, SQLAlchemy 2, FastAPI, pydantic, pytest and hypothesis. Item masters and BOMs are generated with seeds at realistic sizes. No internet, GPU or Docker needed.

## Status

This is the starting scaffold.

| Area | State |
|---|---|
| Model: items (lead time, on hand, safety stock, make/buy), BOM lines, demand, weekly buckets, reference checks | done |
| Low-level codes, BOM cycle detection | done |
| BOM explosion and netting against on-hand stock | done |
| Lot-for-lot planned orders offset by lead time, past-due flag | done |
| CLI: `python -m mrp demo` (bicycle example) | done |
| Safety stock | planned |
| Lot sizing (minimum, multiples, fixed period quantity) | planned |
| Open purchase and work orders, scrap | planned |
| Capacity limits per work center and levelling | planned |
| Pegging | planned |
| Linear-time low-level codes, generated 50,000-item datasets, performance | planned |
| Incremental re-planning, equal to a full re-plan | planned |
| PostgreSQL storage, property-based tests | planned |

`tests/test_mrp.py` has one test marked `xfail(strict=True)`: an item with a
safety stock of 5 is allowed to drop to 2.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
python -m mrp demo
```

## License

MIT, see [LICENSE](LICENSE).
