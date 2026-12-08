#!/usr/bin/env python3
"""Offline, read-only verification of the portable handoff and helper failure cases."""
import csv
import importlib.util
import re
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("weekly", ROOT / "scripts" / "collect_weekly.py")
weekly = importlib.util.module_from_spec(spec)
spec.loader.exec_module(weekly)


def expect_error(call, fragment):
    try:
        call()
    except ValueError as error:
        assert fragment in str(error), str(error)
    else:
        raise AssertionError(f"Expected failure: {fragment}")


def main():
    files = ["README.md", "AGENTS.md", ".gitignore", "START_HERE.md", "AI_PROMPT.md", "SUI_WEEKLY_GUIDE.md", "DESTINATION_MAP.md",
             "REPORT_TEMPLATE.md", "scripts/README.md", "scripts/collect_weekly.py"]
    assert all((ROOT / name).is_file() for name in files)
    for name in files:
        text = (ROOT / name).read_text(encoding="utf-8")
        assert not re.search(r"/Users/[A-Za-z0-9._-]+/", text), name
        assert not re.search(r"sk-[A-Za-z0-9_-]{20,}", text), name
    prompt = (ROOT / "AI_PROMPT.md").read_text(encoding="utf-8")
    assert "13V8tX3rIXZchAfuRaQ0y3rjpX_i91ZZqO8WrYgPLO0g" in prompt
    assert "1OIY8YtwI0Ve-pqi8RBKwHzV6Ky2pdx97gVmCXTgdC5w" in prompt
    assert "Haedal (Sui ecosystem) Upbit listing commentary." in prompt

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "fixture.csv"
        rows = []
        for i in range(14):
            day = datetime(2026, 11, 20) + timedelta(days=i)
            row = {"Date": day.date().isoformat(), **{c: "0" for c in weekly.CORE}}
            row.update({"Impressions": "100", "Engagements": str(10 if i < 7 else 20),
                        "New follows": "3", "Unfollows": "1", "Create Post": "1"})
            rows.append(row)

        def write(source):
            with path.open("w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.DictWriter(stream, fieldnames=["Date", *weekly.CORE])
                writer.writeheader()
                writer.writerows(source)

        write(rows)
        result = weekly.collect_x(path, "2026-12-04", "unconfirmed")
        assert result["weeks"]["current"]["totals"]["Impressions"] == 700
        assert result["weeks"]["current"]["engagement_rate"] == 0.2
        assert result["weeks"]["current"]["net_follows"] == 14
        assert result["wow"]["Engagements"] == 1.0
        write(rows[:-1])
        expect_error(lambda: weekly.collect_x(path, "2026-12-04", "unconfirmed"), "missing dates")
        write(rows + rows[:1])
        expect_error(lambda: weekly.collect_x(path, "2026-12-04", "unconfirmed"), "Duplicate Date")
        rows[0]["Engagements"] = ""
        write(rows)
        expect_error(lambda: weekly.collect_x(path, "2026-12-04", "unconfirmed"), "Missing/non-integer")

    start = datetime(2026, 11, 27)
    end = start + timedelta(days=7)
    candles = [{"market": "KRW-SUI", "unit": 60,
                "candle_date_time_kst": (start + timedelta(hours=i)).isoformat(),
                "candle_date_time_utc": (start + timedelta(hours=i - 9)).isoformat(),
                "candle_acc_trade_price": "100.01"} for i in range(168)]
    selected, missing = weekly.select_hourly(candles, "SUI", start, end)
    assert len(selected) == 168 and not missing
    _, missing = weekly.select_hourly(candles[1:], "SUI", start, end)
    assert missing == [start]
    expect_error(lambda: weekly.select_hourly(candles + candles[:1], "SUI", start, end), "Duplicate")
    expect_error(lambda: weekly.boundaries("2026-12-03"), "must be a Friday")
    assert weekly.csv_date("Fri, Dec 04, 2026").isoformat() == "2026-12-04"
    assert "to=2026-12-04T00%3A00%3A00%2B09%3A00" in weekly.candle_url("upbit", "SUI", 60, end, 200)
    print("PASS: portable files, destinations, credential scan, X totals/rates, missing/duplicate dates, missing/duplicate candles, KST URL boundaries.")


if __name__ == "__main__":
    main()
