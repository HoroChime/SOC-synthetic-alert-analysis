#!/usr/bin/env python3
"""Group synthetic alerts by time window and asset. Standard library only."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIELDS = ["alert_id", "timestamp", "asset", "event", "severity", "source"]
# Allowed values are an assumption: they are the values observed in the practice file.
ALLOWED = {
    "asset": {"LAB-01", "LAB-02", "LAB-03"},
    "event": {"health_check", "login_failed", "policy_denied"},
    "severity": {"low", "medium", "high"},
    "source": {"lab-endpoint", "lab-gateway", "lab-service"},
}


class InputError(Exception):
    """The whole file is unusable."""


def parse_time(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def load(path):
    if not path.is_file():
        raise InputError(f"input file not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        raise InputError("input file is empty")
    if rows[0] != FIELDS:
        raise InputError(f"header must be {','.join(FIELDS)}")
    valid, rejected, seen = [], [], set()
    for line_no, values in enumerate(rows[1:], start=2):
        if not values:
            continue
        row = dict(zip(FIELDS, values))
        reasons = []
        if len(values) != len(FIELDS):
            reasons.append(f"expected {len(FIELDS)} columns, got {len(values)}")
        for field in FIELDS:
            value = row.get(field, "")
            if not value.strip():
                reasons.append(f"missing {field}")
            elif field in ALLOWED and value not in ALLOWED[field]:
                reasons.append(f"invalid {field}: {value}")
        if row.get("timestamp", "").strip():
            try:
                row["_time"] = parse_time(row["timestamp"])
            except ValueError:
                reasons.append(f"invalid timestamp: {row['timestamp']}")
        alert_id = row.get("alert_id", "").strip()
        if alert_id and alert_id in seen:
            reasons.append(f"duplicate alert_id: {alert_id}")
        seen.add(alert_id)
        if reasons:
            rejected.append({"line": line_no, "alert_id": alert_id, "reasons": "; ".join(reasons)})
        else:
            valid.append(row)
    if not valid and not rejected:
        raise InputError("input file has a header but no records")
    return valid, rejected


def window_start(moment, hours):
    return moment.replace(hour=moment.hour - moment.hour % hours, minute=0, second=0)


def review_reason(items):
    """Triage heuristic for ordering human review. It is not a detection rule."""
    reasons = []
    if any(r["severity"] == "high" for r in items):
        reasons.append("contains high severity")
    if sum(r["event"] != "health_check" for r in items) >= 2:
        reasons.append("2+ login_failed/policy_denied")
    return "; ".join(reasons)


def group(rows, hours):
    buckets = defaultdict(list)
    for row in rows:
        buckets[(window_start(row["_time"], hours), row["asset"])].append(row)
    result = []
    for (start, asset), items in sorted(buckets.items()):
        items.sort(key=lambda r: (r["_time"], r["alert_id"]))
        severity = Counter(r["severity"] for r in items)
        event = Counter(r["event"] for r in items)
        reason = review_reason(items)
        result.append({
            "window_start_utc": start.strftime("%Y-%m-%dT%H:%MZ"),
            "window_end_utc": (start + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%MZ"),
            "asset": asset,
            "alerts": len(items),
            "high": severity["high"],
            "medium": severity["medium"],
            "low": severity["low"],
            "health_check": event["health_check"],
            "login_failed": event["login_failed"],
            "policy_denied": event["policy_denied"],
            "review": "yes" if reason else "no",
            "review_reason": reason,
            "alert_ids": " ".join(r["alert_id"] for r in items),
        })
    return result


def asset_summary(rows):
    result = []
    for asset in sorted({r["asset"] for r in rows}):
        items = [r for r in rows if r["asset"] == asset]
        severity = Counter(r["severity"] for r in items)
        event = Counter(r["event"] for r in items)
        result.append({
            "asset": asset, "alerts": len(items),
            "high": severity["high"], "medium": severity["medium"], "low": severity["low"],
            "health_check": event["health_check"], "login_failed": event["login_failed"],
            "policy_denied": event["policy_denied"],
        })
    return result


def write_csv(path, rows, fields=None):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(rows, rejected, groups, assets, hours):
    lines = [
        "# Alert analysis (synthetic data)",
        "",
        f"- Valid alerts: {len(rows)}",
        f"- Rejected rows: {len(rejected)}",
        f"- Window: {hours} h, UTC-aligned",
        f"- Window/asset groups: {len(groups)}",
        f"- Groups marked for review: {sum(g['review'] == 'yes' for g in groups)}",
    ]
    if rows:
        lines.append(f"- Time range: {min(r['timestamp'] for r in rows)} to {max(r['timestamp'] for r in rows)}")
    for title, table, cols in [
        ("By asset", assets, list(assets[0]) if assets else []),
        ("By time window and asset", groups,
         ["window_start_utc", "asset", "alerts", "high", "login_failed", "policy_denied", "review_reason"]),
    ]:
        if table:
            lines += ["", f"## {title}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            lines += ["| " + " | ".join(str(r[c]) or "-" for c in cols) + " |" for r in table]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--window-hours", type=int, default=6, choices=[1, 2, 3, 4, 6, 8, 12, 24])
    args = parser.parse_args()
    try:
        rows, rejected = load(args.input)
    except (InputError, UnicodeDecodeError, csv.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    groups = group(rows, args.window_hours)
    assets = asset_summary(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    # Remove earlier results so a rerun can never leave stale files behind.
    for name in ("grouped_alerts.csv", "asset_summary.csv", "rejected_rows.csv", "alert_analysis.md"):
        (args.out / name).unlink(missing_ok=True)
    if groups:
        write_csv(args.out / "grouped_alerts.csv", groups)
        write_csv(args.out / "asset_summary.csv", assets)
    write_csv(args.out / "rejected_rows.csv", rejected, ["line", "alert_id", "reasons"])
    (args.out / "alert_analysis.md").write_text(
        report(rows, rejected, groups, assets, args.window_hours), encoding="utf-8")
    print(f"valid={len(rows)} rejected={len(rejected)} groups={len(groups)}")
    for item in rejected:
        print(f"REJECTED line {item['line']}: {item['reasons']}", file=sys.stderr)
    return 2 if rejected else 0


if __name__ == "__main__":
    sys.exit(main())
