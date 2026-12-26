# Alert analysis (synthetic data)

- Valid alerts: 24
- Rejected rows: 0
- Window: 6 h, UTC-aligned
- Window/asset groups: 12
- Groups marked for review: 7
- Time range: 2026-01-01T08:00:00Z to 2026-01-02T07:00:00Z

## By asset

| asset | alerts | high | medium | low | health_check | login_failed | policy_denied |
|---|---|---|---|---|---|---|---|
| LAB-01 | 9 | 3 | 2 | 4 | 6 | 2 | 1 |
| LAB-02 | 7 | 2 | 1 | 4 | 1 | 2 | 4 |
| LAB-03 | 8 | 1 | 7 | 0 | 3 | 3 | 2 |

## By time window and asset

| window_start_utc | asset | alerts | high | login_failed | policy_denied | review_reason |
|---|---|---|---|---|---|---|
| 2026-01-01T06:00Z | LAB-01 | 1 | 0 | 0 | 0 | - |
| 2026-01-01T06:00Z | LAB-02 | 1 | 0 | 1 | 0 | - |
| 2026-01-01T06:00Z | LAB-03 | 2 | 0 | 0 | 1 | - |
| 2026-01-01T12:00Z | LAB-01 | 2 | 0 | 0 | 0 | - |
| 2026-01-01T12:00Z | LAB-02 | 1 | 0 | 0 | 1 | - |
| 2026-01-01T12:00Z | LAB-03 | 3 | 0 | 2 | 0 | 2+ login_failed/policy_denied |
| 2026-01-01T18:00Z | LAB-01 | 2 | 2 | 1 | 0 | contains high severity |
| 2026-01-01T18:00Z | LAB-02 | 4 | 1 | 1 | 2 | contains high severity; 2+ login_failed/policy_denied |
| 2026-01-02T00:00Z | LAB-01 | 3 | 0 | 1 | 1 | 2+ login_failed/policy_denied |
| 2026-01-02T00:00Z | LAB-03 | 3 | 1 | 1 | 1 | contains high severity; 2+ login_failed/policy_denied |
| 2026-01-02T06:00Z | LAB-01 | 1 | 1 | 0 | 0 | contains high severity |
| 2026-01-02T06:00Z | LAB-02 | 1 | 1 | 0 | 1 | contains high severity |
