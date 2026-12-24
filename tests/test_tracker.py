import json
import shutil
import sys
from datetime import date
from pathlib import Path

import pytest

SKILL = Path(__file__).parent.parent / "job-hunt-assistant"
sys.path.insert(0, str(SKILL / "scripts"))
import tracker  # noqa: E402

TODAY = date(2026, 12, 1)


@pytest.fixture
def path(tmp_path):
    """A fresh copy of the real template, so tests fail if the two drift apart."""
    return Path(shutil.copy(SKILL / "templates" / "tracker.csv", tmp_path / "tracker.csv"))


@pytest.fixture
def rows():
    return []


def add(rows, company="Canva", role="Graduate Engineer", **kw):
    return tracker.add(rows, tracker.COLUMNS, company, role, today=TODAY, **kw)


def test_add_sets_id_dates_and_status(rows):
    row = add(rows)
    assert (row["#"], row["Status"]) == ("1", "Applied")
    assert (row["Date applied"], row["Follow-up date"]) == ("2026-12-01", "2026-12-08")


def test_ids_continue_from_highest(rows):
    add(rows)
    rows[0]["#"] = "41"
    assert add(rows, "Atlassian")["#"] == "42"


def test_duplicate_is_rejected_despite_formatting(rows):
    add(rows)
    with pytest.raises(tracker.TrackerError, match="#1"):
        add(rows, " CANVA Pty. Ltd", "graduate  engineer")
    assert len(rows) == 1


def test_duplicate_can_be_allowed(rows):
    add(rows)
    assert add(rows, allow_duplicate=True)["#"] == "2"


def test_blank_company_is_rejected(rows):
    with pytest.raises(tracker.TrackerError):
        add(rows, "  ")


def test_closing_an_application_clears_follow_up(rows):
    add(rows)
    row = tracker.update(rows, 1, status="rejected")
    assert (row["Status"], row["Follow-up date"]) == ("Rejected", "")


def test_failed_update_changes_nothing(rows):
    add(rows)
    before = dict(rows[0])
    with pytest.raises(tracker.TrackerError, match="YYYY-MM-DD"):
        tracker.update(rows, 1, status="Interview", follow_up="next week")
    assert rows[0] == before


def test_update_errors_are_helpful(rows):
    add(rows)
    with pytest.raises(tracker.TrackerError, match="Assessment"):
        tracker.update(rows, 1, status="Ghosted")
    with pytest.raises(tracker.TrackerError, match="id 9"):
        tracker.update(rows, 9, status="Offer")


def test_followups_only_lists_due_and_waiting(rows):
    add(rows, "Due", applied="2026-11-20")
    add(rows, "NotYet")
    add(rows, "Interviewing", applied="2026-11-01")
    tracker.update(rows, 3, status="Interview")
    add(rows, "ExcelDate")
    rows[3]["Follow-up date"] = "1/12/2026"
    result = tracker.followups(rows, TODAY)
    assert [(r["Company"], r["days_overdue"]) for r in result["due"]] == [("Due", 4)]
    assert [r["#"] for r in result["unreadable_dates"]] == ["4"]


def test_stats_by_channel(rows):
    add(rows, "A", **{"Applied via": "Indeed"})
    add(rows, "B", **{"Applied via": "Indeed"})
    add(rows, "C", **{"Applied via": "Company site"})
    tracker.update(rows, 1, status="Rejected")
    tracker.update(rows, 3, status="Interview")
    result = tracker.stats(rows)
    assert result["reply_rate_percent"] == 66.7
    assert result["by_channel"]["Indeed"]["reply_rate_percent"] == 50.0


def test_stats_on_empty_tracker(rows):
    assert tracker.stats(rows)["reply_rate_percent"] == 0.0


def test_command_line_round_trip(path, capsys):
    base = ["--file", str(path)]
    assert tracker.main(base + ["add", "Smith, Jones", "Dev", "--via", "Seek"]) == 0
    assert tracker.main(base + ["update", "1", "--status", "Interview"]) == 0
    capsys.readouterr()
    assert tracker.main(base + ["stats"]) == 0
    assert json.loads(capsys.readouterr().out)["by_status"] == {"Interview": 1}
    assert tracker.load(path)[1][0]["Company"] == "Smith, Jones"


def test_command_line_error_leaves_file_alone(path, capsys):
    before = path.read_bytes()
    assert tracker.main(["--file", str(path), "update", "5", "--status", "Offer"]) == 1
    assert "id 5" in capsys.readouterr().err
    assert path.read_bytes() == before


def test_extra_columns_and_excel_marker_survive(path):
    path.write_text(",".join(tracker.COLUMNS) + ",Salary\n1,A,B" + "," * 9 + ",90k\n",
                    encoding="utf-8-sig")
    assert tracker.main(["--file", str(path), "update", "1", "--status", "Offer"]) == 0
    assert tracker.load(path)[1][0]["Salary"] == "90k"


def test_broken_or_missing_files_are_reported(path, tmp_path):
    with pytest.raises(tracker.TrackerError, match="No tracker"):
        tracker.load(tmp_path / "nope.csv")
    path.write_text(",".join(tracker.COLUMNS) + "\n1,Smith, Jones,Dev\n")
    with pytest.raises(tracker.TrackerError, match="row 1"):
        tracker.load(path)
