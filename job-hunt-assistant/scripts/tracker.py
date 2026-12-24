#!/usr/bin/env python3
"""Command-line tool for the job tracker (tracker.csv).

Claude decides WHAT to record; this script does the parts that must be exact:
ids, dates, duplicate checks, status rules and statistics.
Standard library only. Results print as JSON; problems go to stderr with exit code 1.
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from datetime import date, timedelta

STATUSES = ["Applied", "Assessment", "Interview", "Offer", "Rejected", "No reply"]
REPLIED = {"Assessment", "Interview", "Offer", "Rejected"}
CLOSED = {"Offer", "Rejected", "No reply"}
COLUMNS = ["#", "Company", "Role", "Date applied", "Status", "Next step",
           "Follow-up date", "Resume version", "Cover letter", "Applied via",
           "Location", "Notes"]


class TrackerError(Exception):
    """A problem the user or Claude can fix. The message says how."""


# ---------- reading and writing ----------

def load(path):
    """Return (columns, rows). Extra columns the user has added are kept."""
    try:
        # utf-8-sig also accepts the invisible marker Excel adds to CSV files
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            columns, rows = list(reader.fieldnames or []), list(reader)
    except FileNotFoundError:
        raise TrackerError(f"No tracker at {path}. Copy templates/tracker.csv there first.")
    missing = [c for c in COLUMNS if c not in columns]
    if missing:
        raise TrackerError(f"Tracker is missing columns: {', '.join(missing)}")
    for line, row in enumerate(rows, start=1):
        if None in row or None in row.values():
            raise TrackerError(f"Application row {line} has the wrong number of cells. "
                               "Put quotes around any cell that contains a comma.")
    return columns, rows


def save(path, columns, rows):
    """Write a temp file, then swap it in, so a crash can't leave half a tracker."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, temp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        shutil.copymode(path, temp)  # temp files start private; keep the original permissions
        os.replace(temp, path)
    except BaseException:
        os.unlink(temp)
        raise


# ---------- checks ----------

def normalise(text):
    """'  Canva  Pty. Ltd ' and 'canva' should count as the same company."""
    words = re.findall(r"\w+", text.lower())
    return " ".join(w for w in words if w not in {"pty", "ltd", "limited", "inc"})


def check_status(text):
    for status in STATUSES:
        if status.lower() == text.strip().lower():
            return status
    raise TrackerError(f"Unknown status '{text}'. Use one of: {', '.join(STATUSES)}")


def check_date(text):
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise TrackerError(f"'{text}' is not a valid date. Use YYYY-MM-DD.")


# ---------- commands ----------

def add(rows, columns, company, role, today, applied=None, follow_up_days=7,
        allow_duplicate=False, **details):
    if not company.strip() or not role.strip():
        raise TrackerError("Company and role can't be empty.")
    key = (normalise(company), normalise(role))
    for row in rows:
        if key == (normalise(row["Company"]), normalise(row["Role"])) and not allow_duplicate:
            raise TrackerError(f"Already tracked as #{row['#']} ({row['Company']}, {row['Role']}). "
                               "Use --allow-duplicate if this is a new application.")
    applied_on = check_date(applied) if applied else today
    row = dict.fromkeys(columns, "")
    row.update({k: v for k, v in details.items() if v})
    row.update({
        "#": str(max((int(r["#"]) for r in rows if r["#"].isdigit()), default=0) + 1),
        "Company": company.strip(),
        "Role": role.strip(),
        "Date applied": applied_on.isoformat(),
        "Status": "Applied",
        "Follow-up date": (applied_on + timedelta(days=follow_up_days)).isoformat(),
    })
    rows.append(row)
    return row


def update(rows, row_id, status=None, next_step=None, follow_up=None):
    matches = [r for r in rows if r["#"] == str(row_id)]
    if len(matches) != 1:
        raise TrackerError(f"Expected one application with id {row_id}, found {len(matches)}.")
    if status is None and next_step is None and follow_up is None:
        raise TrackerError("Nothing to update. Give --status, --next-step or --follow-up.")
    # Check every value before changing the row, so a bad one changes nothing
    changes = {}
    if status is not None:
        changes["Status"] = check_status(status)
        if changes["Status"] in CLOSED:
            changes["Follow-up date"] = ""
    if next_step is not None:
        changes["Next step"] = next_step
    if follow_up is not None:
        changes["Follow-up date"] = check_date(follow_up).isoformat()
    matches[0].update(changes)
    return matches[0]


def followups(rows, today):
    """Applications still waiting on a reply whose follow-up date has arrived."""
    due, unreadable = [], []
    for row in rows:
        if row["Status"].strip().lower() != "applied" or not row["Follow-up date"].strip():
            continue
        try:
            when = check_date(row["Follow-up date"])
        except TrackerError:  # e.g. Excel rewrote it as 1/12/2026: report, don't guess
            unreadable.append({"#": row["#"], "Follow-up date": row["Follow-up date"]})
            continue
        if when <= today:
            due.append({"#": row["#"], "Company": row["Company"], "Role": row["Role"],
                        "days_overdue": (today - when).days})
    due.sort(key=lambda item: -item["days_overdue"])
    return {"due": due, "unreadable_dates": unreadable}


def stats(rows):
    statuses = [check_status(r["Status"]) for r in rows]
    sent, replied = Counter(), Counter()
    for row, status in zip(rows, statuses):
        channel = row["Applied via"].strip() or "Unknown"
        sent[channel] += 1
        replied[channel] += status in REPLIED

    def rate(part, whole):
        return round(100 * part / whole, 1) if whole else 0.0

    return {
        "total": len(rows),
        "by_status": dict(Counter(statuses)),
        "reply_rate_percent": rate(sum(replied.values()), len(rows)),
        "by_channel": {c: {"sent": n, "replied": replied[c],
                           "reply_rate_percent": rate(replied[c], n)}
                       for c, n in sent.most_common()},
    }


# ---------- command line ----------

def build_parser():
    parser = argparse.ArgumentParser(description="Manage a job application tracker.")
    parser.add_argument("--file", default="my-job-hunt/tracker.csv", help="path to tracker.csv")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("add", help="record a new application")
    p.add_argument("company")
    p.add_argument("role")
    p.add_argument("--applied", help="YYYY-MM-DD, default today")
    p.add_argument("--follow-up-days", type=int, default=7)
    p.add_argument("--allow-duplicate", action="store_true")
    p.add_argument("--via", dest="Applied via")
    p.add_argument("--location", dest="Location")
    p.add_argument("--resume", dest="Resume version")
    p.add_argument("--cover-letter", dest="Cover letter", choices=["Y", "N"])
    p.add_argument("--notes", dest="Notes")

    p = commands.add_parser("update", help="change an application")
    p.add_argument("row_id", type=int)
    p.add_argument("--status", help=", ".join(STATUSES))
    p.add_argument("--next-step")
    p.add_argument("--follow-up", help="YYYY-MM-DD")

    commands.add_parser("followups", help="list follow-ups that are due")
    commands.add_parser("stats", help="counts and reply rates")
    return parser


def main(argv=None):
    options = vars(build_parser().parse_args(argv))
    path, command = options.pop("file"), options.pop("command")
    try:
        columns, rows = load(path)
        if command == "add":
            result = add(rows, columns, today=date.today(), **options)
        elif command == "update":
            result = update(rows, **options)
        elif command == "followups":
            result = followups(rows, date.today())
        else:
            result = stats(rows)
        if command in ("add", "update"):
            save(path, columns, rows)
    except TrackerError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
