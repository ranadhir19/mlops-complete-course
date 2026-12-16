# The Azure run, step by step — and its local equivalent

This file is configuration and correspondence notes only: the
runnable proof in this topic is the local run
(`deploy/local/run_deployment.py`). Every Azure step below names
its local equivalent, so the whole pattern can be run with no cloud
account, and no lesson depends on a paid tier. The steps are
described from the course's own design, in the course's own words.

| Step | Azure form | Local equivalent (built and run here) |
|---|---|---|
| Package each version | Each bundle is packaged as a container image identified by its bundle version | The two `ServiceInstance` objects in `deploy/local/service.py`, identified by model version, hashes verified against the registry records before any split |
| Place versions behind one endpoint | A managed endpoint holds both revisions | The `Router` in `deploy/local/router.py` holds both instances |
| Split traffic by configuration | The endpoint's traffic percentages are set from `deploy/canary.json` | The router reads the same `deploy/canary.json`; at 5 percent, every request whose index mod 100 is below 5 goes to the candidate |
| Compare per version | The endpoint's per-version records are read over the promotion window | The run record's per-phase `answered_by` counts, from the same fields the contract returns |
| Arm the rollback trigger | A platform alert on the candidate's error rate rewrites the candidate's traffic share to zero | `deploy/trigger.py`: error rate over the configured 20-request window against the configured 0.10 ceiling; on breach the router's candidate share is rewritten to 0 and a firing record is written |
| Record the firing | The alert's firing is logged with its threshold and observed value | `deploy/local/run_record.json` carries the firing record: threshold, observed value, window, version withdrawn |

Genuine differences, named honestly: the platform adds managed
scaling, availability across machines, and its own alerting
machinery; the local run has none of those, and claims none. What
transfers is the pattern — configuration-held shares, a stated
ceiling, an automated withdrawal, and a record of the firing.
