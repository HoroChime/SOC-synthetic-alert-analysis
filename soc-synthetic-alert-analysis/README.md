# Synthetic Alert Analysis: Defensive Incident Response Lab (Simulated)

Groups synthetic alerts by time window and asset, rejects bad rows with a reason, and records validation evidence.
All data is **synthetic**. This is a practice project, not a real client engagement or a production detection tool.

## Run it
Python 3.10+ (tested on 3.13). No third-party packages.

```bash
python3 src/analyze_alerts.py data/working/practice-data-working.csv   # writes output/
python3 tests/run_validation.py                          # writes evidence/
```
Optional: `--window-hours` (1, 2, 3, 4, 6, 8, 12, 24; default 6) and `--out DIR`.
Exit codes: `0` success, `1` unusable file (nothing written), `2` finished with rejected rows.

## Workflow
1. `data/practice-data.csv`: supplied original (24 records, 6 fields), never modified.
2. `data/working/practice-data-working.csv`: separate working copy, used as the script input.
3. `src/analyze_alerts.py`: validates rows, then groups them by (window, asset).
4. `output/`: results.

Tools: Python 3 standard library (`csv`, `datetime`, `argparse`, `subprocess`).

### Input fields
| Field | Meaning / unit |
|---|---|
| alert_id | Synthetic identifier, kept as text |
| timestamp | ISO 8601 date/time, UTC (`Z`) |
| asset | Fictional asset name |
| event | Fictional event type |
| severity | Fictional category: low, medium, high |
| source | Fictional alert source |

### Changes to the data
None. The working copy is identical to the original, and no values were filled, edited or removed.

### Additional synthetic inputs
These files in `tests/inputs/` were created for validation only. They are synthetic, not supplied data:
`empty.csv`, `header_only.csv`, `missing_value.csv`, `constraint_violation.csv` (record IDs start with `TEST-`).

| Output | Contents |
|---|---|
| [alert_analysis.md](output/alert_analysis.md) | Readable report |
| [grouped_alerts.csv](output/grouped_alerts.csv) | One row per window and asset, with alert IDs |
| [asset_summary.csv](output/asset_summary.csv) | Totals per asset |
| [rejected_rows.csv](output/rejected_rows.csv) | Rejected rows and reasons (empty for the practice file) |

Source definitions: [data-dictionary.csv](data/data-dictionary.csv).

## Results
24 valid alerts, 0 rejected, 12 window/asset groups, 7 marked for review.

| Asset | Alerts | High | Medium | Low | health_check | login_failed | policy_denied |
|---|---|---|---|---|---|---|---|
| LAB-01 | 9 | 3 | 2 | 4 | 6 | 2 | 1 |
| LAB-02 | 7 | 2 | 1 | 4 | 1 | 2 | 4 |
| LAB-03 | 8 | 1 | 7 | 0 | 3 | 3 | 2 |

Observations:
- LAB-02, window 2026-01-01 18:00 UTC, has the most alerts in one group (4), including one high.
- LAB-01 has the most high-severity alerts (3), but two of them are `health_check` events. I would query that severity labelling with the data owner.

## Validation
Results: [validation-template.csv](evidence/validation-template.csv) (the supplied template, filled in), with a console log per case in `evidence/`.

| ID | Case | Expected | Result |
|---|---|---|---|
| T01 | Normal input | exit 0, 24 valid | PASS |
| T02 | Empty input | exit 1, no output | PASS |
| T03 | Invalid severity and duplicate ID | exit 2, 2 rows rejected | PASS |
| T04 | Missing field value | exit 2, row rejected | PASS |
| T05 | Header only | exit 1, no output | PASS |
| T06 | File not found | exit 1, no output | PASS |

The checks compare exit code, console messages and (for unusable files) that nothing was written. They do not compare every output value.

## Decisions and assumptions
- **6-hour UTC windows** (00, 06, 12, 18): short enough to show clusters, long enough to group more than one alert.
- **Allowed values** for asset, event, severity and source are those seen in the practice file. The data dictionary does not define them.
- **Bad rows are rejected, not repaired.** Missing values are never filled in.
- **Duplicate IDs:** the first occurrence is processed and later ones are rejected.
- **Review flag:** a group is marked if it has any high severity alert, or 2+ `login_failed`/`policy_denied` events.
- **No earlier task output was used.** The baseline is the supplied practice file.

## Limitations
- The review flag is a simple triage heuristic I chose. It has not been tested for detection accuracy.
- It marks 7 of 12 groups, so it narrows the queue only slightly.
- Fixed windows can split related alerts across a boundary. The number of marked groups was 6, 7, 6 and 6 for 1, 6, 12 and 24 hour windows; the group counts differ, so compare them with care.
- No correlation across assets, no user or IP context, and no baseline of normal activity.
- 24 synthetic records say nothing about real-world performance.

## Author
Horoiheoma Chimezie
