# mrp-engine

Material requirements planning: given customer orders and forecasts, work out
what to buy, what to make and when, across a multi-level bill of materials,
then re-plan only what changes when demand moves.

## Targets

- full plan for 50,000 items with 10-level BOMs in under 30 s on 4 cores
- incremental re-plan after a demand change in under 2 s, identical to a full re-plan
- no period ends below safety stock unless flagged as impossible
- pegging always adds up: every planned quantity traced to the demand it serves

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
