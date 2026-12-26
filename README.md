# SOC-synthetic-alert-analysis
Simulated SOC lab: groups synthetic security alerts by time window and asset in Python, with validation evidence.
# Synthetic Alert Analysis (Simulated SOC Lab)

Groups synthetic security alerts by time window and asset. **All data is synthetic**; this is a practice project.

## Run
Python 3.10+, standard library only.

```bash
python3 src/analyze_alerts.py data/working/practice-data-working.csv
python3 tests/run_validation.py
```

## Workflow
`data/practice-data.csv` (original) → `data/working/` (identical copy) → validate → group → `output/`

**Fields:** `alert_id` (text ID), `timestamp` (ISO 8601, UTC), `asset`, `event`, `severity` (low/medium/high), `source`

## Results
24 valid alerts, 0 rejected, 12 groups, 7 marked for review.

| Asset | Alerts | High severity |
|---|---|---|
| LAB-01 | 9 | 3 |
| LAB-02 | 7 | 2 |
| LAB-03 | 8 | 1 |


Full report: [output/alert_analysis.md](output/alert_analysis.md)



## Validation
6/6 cases passed: normal, empty file, constraint violation, missing value, header only, file not found.
Evidence: [validation-template.csv](evidence/validation-template.csv) and logs in `evidence/`.
Test files in `tests/inputs/` are synthetic and created for validation.

## Decisions and assumptions
- 6-hour UTC windows.
- Allowed values are those seen in the practice data.
- Invalid rows and repeat IDs are rejected; missing values are never filled in.
- Review if a group has a high-severity alert, or 2+ failed logins/policy denials.
- No earlier task output was available, so the practice file is the baseline.

## Limitations
- The review rule is a simple, untested triage aid.
- Fixed windows can split related alerts.
- Small synthetic dataset; no real-world performance claim.

**Author:** Horoiheoma Chimezie
