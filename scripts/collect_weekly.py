#!/usr/bin/env python3
"""Portable read-only helpers. Python >=3.10; standard library only.

Never writes to Google, never reads credentials, never sends messages.
--report-date is the Friday following the seven-day activity window.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

KST = timezone(timedelta(hours=9))
ASSETS = ("SOL", "SUI", "AVAX", "APT", "SEI")
CORE = ("Impressions", "Engagements", "Replies", "Reposts", "New follows", "Unfollows", "Create Post")
EXTRA = ("Likes", "Bookmarks", "Shares", "Profile visits", "Video views", "Media views")
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def boundaries(report_date: str) -> tuple[datetime, datetime, datetime]:
    end = datetime.combine(date.fromisoformat(report_date), datetime.min.time())
    if end.weekday() != 4:
        raise ValueError("--report-date must be a Friday. Use manual analysis for a custom window.")
    if end.replace(tzinfo=KST) > datetime.now(KST):
        raise ValueError("Activity window has not ended in KST.")
    return end - timedelta(days=14), end - timedelta(days=7), end


def csv_date(value: str) -> date:
    value = value.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value)
    match = re.fullmatch(r"[A-Za-z]{3}, ([A-Za-z]{3}) (\d{1,2}), (\d{4})", value)
    if not match or match[1] not in MONTHS:
        raise ValueError(f"Unsupported Date format: {value!r}; inspect source instead of guessing.")
    return date(int(match[3]), MONTHS[match[1]], int(match[2]))


def integer(value: str | None, column: str, day: date) -> int:
    text = (value or "").strip().replace(",", "")
    if not re.fullmatch(r"\d+", text):
        raise ValueError(f"Missing/non-integer {column!r} on {day}: {value!r}")
    return int(text)


def collect_x(path: Path, report_date: str, csv_timezone: str) -> dict:
    previous, start, end = boundaries(report_date)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        headers = reader.fieldnames or []
        missing = set(("Date",) + CORE) - set(headers)
        if missing:
            raise ValueError(f"Missing CSV columns: {sorted(missing)}")
        records = {}
        for row in reader:
            day = csv_date(row["Date"])
            if not previous.date() <= day < end.date():
                continue
            if day in records:
                raise ValueError(f"Duplicate Date in selected window: {day}")
            records[day] = row
    output = {
        "source_file": path.name,
        "collected_at": datetime.now(KST).isoformat(),
        "activity_boundaries_timezone": "Asia/Seoul",
        "csv_date_timezone": csv_timezone,
        "timezone_note": "Date rows are not shifted. Confirm the export timezone before treating these as KST daily totals.",
        "report_date": report_date,
        "weeks": {},
    }
    for label, a, b in (("previous", previous, start), ("current", start, end)):
        days = [(a + timedelta(days=i)).date() for i in range(7)]
        missing_days = [str(d) for d in days if d not in records]
        if missing_days:
            raise ValueError(f"Incomplete {label} week; missing dates: {missing_days}")
        columns = CORE + tuple(c for c in EXTRA if c in headers)
        totals = {c: sum(integer(records[d][c], c, d) for d in days) for c in columns}
        output["weeks"][label] = {
            "start": a.date().isoformat(), "end_inclusive": (b - timedelta(days=1)).date().isoformat(),
            "days": [str(d) for d in days], "totals": totals,
            "net_follows": totals["New follows"] - totals["Unfollows"],
            "engagement_rate": totals["Engagements"] / totals["Impressions"] if totals["Impressions"] else None,
        }
    before = output["weeks"]["previous"]["totals"]
    after = output["weeks"]["current"]["totals"]
    output["wow"] = {k: after[k] / before[k] - 1 if before[k] else None for k in after}
    return output


def request_json(url: str) -> list:
    for attempt in range(5):
        try:
            with urlopen(Request(url, headers={"Accept": "application/json", "User-Agent": "SuiWeeklyReadOnly/1.0"}), timeout=25) as response:
                result = json.loads(response.read().decode("utf-8"), parse_float=Decimal)
            if not isinstance(result, list):
                raise ValueError(f"Unexpected API body at {url}: {type(result).__name__}")
            return result
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise RuntimeError(f"HTTP {error.code}: {url}") from error
            retry = error.headers.get("Retry-After", "")
            delay = max(2 ** attempt, float(retry) if retry.isdigit() else 0)
            if delay > 60:
                raise RuntimeError("Server requested a longer wait; stop and retry later.") from error
            print(f"HTTP {error.code}; waiting {delay}s", file=sys.stderr, flush=True)
            time.sleep(delay)
        except (URLError, TimeoutError) as error:
            if attempt == 4:
                raise RuntimeError(f"Network failed: {url}") from error
            time.sleep(2 ** attempt)
    raise RuntimeError("Retry limit exceeded")


def candle_url(exchange: str, asset: str, unit: int, end: datetime, count: int) -> str:
    to = end.isoformat() + ("+09:00" if exchange == "upbit" else "")
    return f"https://api.{exchange}.com/v1/candles/minutes/{unit}?" + urlencode({"market": "KRW-" + asset, "count": count, "to": to})


def select_hourly(data: list, asset: str, start: datetime, end: datetime) -> tuple[list, list]:
    expected = {start + timedelta(hours=i) for i in range(int((end - start).total_seconds() / 3600))}
    selected, seen = [], set()
    for row in data:
        if row.get("market") != "KRW-" + asset or row.get("unit") != 60:
            raise ValueError("Unexpected market or candle unit")
        stamp = datetime.fromisoformat(row["candle_date_time_kst"])
        if not start <= stamp < end:
            continue
        if stamp in seen or stamp not in expected:
            raise ValueError(f"Duplicate or non-hourly timestamp: {stamp}")
        utc = datetime.fromisoformat(row["candle_date_time_utc"])
        if stamp - utc != timedelta(hours=9):
            raise ValueError("API UTC/KST timestamps disagree")
        if Decimal(str(row["candle_acc_trade_price"])) < 0:
            raise ValueError("Negative turnover")
        seen.add(stamp)
        selected.append(row)
    return selected, sorted(expected - seen)


def collect_market(exchange: str, asset: str, label: str, start: datetime, end: datetime) -> dict:
    url = candle_url(exchange, asset, 60, end, 200)
    raw = request_json(url)
    selected, missing = select_hourly(raw, asset, start, end)
    if len(missing) > 24:
        raise ValueError(f"More than 24 missing hours for {exchange} {asset}; inspect market/history manually.")
    checks = []
    for hour in missing:
        time.sleep(0.4)
        check_url = candle_url(exchange, asset, 5, hour + timedelta(hours=1), 20)
        candles = request_json(check_url)
        if not candles or any(r.get("market") != "KRW-" + asset or r.get("unit") != 5 for r in candles):
            raise ValueError(f"Cannot verify missing hour {exchange} {asset} {hour}")
        stamps = [datetime.fromisoformat(r["candle_date_time_kst"]) for r in candles]
        if any(t >= hour for t in stamps):
            raise ValueError(f"Unresolved hourly gap {exchange} {asset} {hour}; five-minute data is inconsistent.")
        checks.append({"hour_kst": hour.isoformat(), "source_url": check_url,
                       "latest_5m_candle_kst": max(stamps).isoformat(), "status": "no-trade interval verified"})
    quote = sum((Decimal(str(r["candle_acc_trade_price"])) for r in selected), Decimal(0))
    daily = []
    for i in range(7):
        day = (start + timedelta(days=i)).date().isoformat()
        amount = sum((Decimal(str(r["candle_acc_trade_price"])) for r in selected
                      if r["candle_date_time_kst"].startswith(day)), Decimal(0))
        daily.append({"date_kst": day, "quote_krw": str(amount)})
    return {"exchange": exchange, "asset": asset, "week": label,
            "start_kst": start.isoformat(), "end_exclusive_kst": end.isoformat(),
            "quote_krw": str(quote), "quote_krw_bn": str(quote / Decimal(10**9)),
            "traded_hours": len(selected), "verified_no_trade_hours": checks,
            "source_url": url, "daily": daily, "raw_response": raw}


def collect_trading(report_date: str, assets: list[str]) -> dict:
    previous, start, end = boundaries(report_date)
    data = []
    for exchange in ("upbit", "bithumb"):
        for asset in assets:
            for label, a, b in (("previous", previous, start), ("current", start, end)):
                print(f"Collecting {exchange} {asset} {label}...", file=sys.stderr, flush=True)
                data.append(collect_market(exchange, asset, label, a, b))
                time.sleep(0.4)
    rows = []
    for asset in assets:
        values = {(r["exchange"], r["week"]): Decimal(r["quote_krw"]) / Decimal(10**9)
                  for r in data if r["asset"] == asset}
        upbit, bithumb = values[("upbit", "current")], values[("bithumb", "current")]
        before = values[("upbit", "previous")] + values[("bithumb", "previous")]
        rows.append({"week_start": start.date().isoformat(),
                     "week_end": (end - timedelta(days=1)).date().isoformat(), "asset": asset,
                     "upbit_krw_bn": str(upbit), "bithumb_krw_bn": str(bithumb),
                     "combined_krw_bn": str(upbit + bithumb),
                     "wow": str((upbit + bithumb) / before - 1) if before else None})
    return {"report_date": report_date, "collected_at": datetime.now(KST).isoformat(),
            "method": "KRW spot; sum hourly candle_acc_trade_price; KST Friday–Thursday; missing hours checked with 5m candles.",
            "complete_five_asset_set": set(assets) == set(ASSETS), "rows": rows, "data": data}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    x = commands.add_parser("x", help="Aggregate account overview CSV; previous and current seven-day windows")
    x.add_argument("--csv", required=True, type=Path)
    x.add_argument("--csv-timezone", default="unconfirmed; verify export settings")
    trading = commands.add_parser("trading", help="Read public Upbit/Bithumb candles; no API key")
    trading.add_argument("--assets", nargs="+", choices=ASSETS, default=list(ASSETS),
                         help="Use all five in production; a subset is for a limited connection check only")
    for command in (x, trading):
        command.add_argument("--report-date", required=True, help="Friday YYYY-MM-DD; end exclusive")
        command.add_argument("--out", required=True, type=Path, help="New JSON output path (must not exist)")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output already exists. Use a new filename to preserve evidence.")
    try:
        if args.command == "x":
            result = collect_x(args.csv, args.report_date, args.csv_timezone)
        else:
            if len(set(args.assets)) != len(args.assets):
                raise ValueError("Duplicate assets")
            result = collect_trading(args.report_date, args.assets)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2, default=str)
        print(f"Saved {args.out}")
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        parser.exit(1, f"Stopped without publishing: {error}\n")


if __name__ == "__main__":
    main()
