"""Normalize mock trade instructions. Fake data only."""
import csv
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

SIDES = {"B": "BUY", "BUY": "BUY", "S": "SELL", "SELL": "SELL"}
ISIN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y")


def parse_date(value):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"unrecognized date: {value!r}")


def normalize_row(row):
    side = SIDES.get(row["side"].strip().upper())
    if side is None:
        raise ValueError(f"unknown side: {row['side']!r}")
    isin = row["isin"].strip().upper()
    if not ISIN.match(isin):
        raise ValueError(f"bad ISIN format: {isin!r}")
    currency = row["currency"].strip().upper()
    if not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError(f"bad currency: {currency!r}")
    try:
        quantity = int(row["quantity"].replace(",", ""))
        price = Decimal(row["price"]).quantize(Decimal("0.0001"))
    except (ValueError, InvalidOperation) as exc:
        raise ValueError(f"bad number in trade {row.get('trade_id')}") from exc
    return {
        "trade_id": row["trade_id"].strip(),
        "side": side,
        "isin": isin,
        "quantity": quantity,
        "price": str(price),
        "currency": currency,
        "settle_date": parse_date(row["settle_date"]),
    }


def normalize(lines):
    trades, errors = [], []
    for line_no, row in enumerate(csv.DictReader(lines), start=2):
        try:
            trades.append(normalize_row(row))
        except ValueError as exc:
            errors.append({"line": line_no, "error": str(exc)})
    return {"trades": trades, "errors": errors}
