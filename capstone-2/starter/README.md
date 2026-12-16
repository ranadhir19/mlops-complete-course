# Capstone 2 starter

The provided material for Capstone 2 (see `../brief.md`):
`service.py` (the serving skeleton), `compression.py` (the
compression script), `canary.json` and `monitor.py` (the canary
configuration and its monitor), plus the registered model's data
(`sales_raw.csv`, `promotions.csv`), the registry record and the
course evaluation set.

**This starter is deliberately not safe to ship.** Three failures
are planted across it, of the kinds the brief names: a contract
fault, a compression trap, and a disarmed rollback. Do not deploy
the starter as it stands; demonstrating and curing the failures is
the capstone. The load-test harness is the MLO 2.04 build in
`module-2/mlo-2.04/`, which the brief permits you to reuse.
