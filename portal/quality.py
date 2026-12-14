import csv
import io
import sys
from ctypes import c_long, sizeof
from collections import Counter
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

RULES = {"required": "Required", "unique": "Unique", "email": "Email", "number": "Number"}
# Older Python versions accept a C long here, which is narrower on Windows.
try:
    csv.field_size_limit(sys.maxsize)
except OverflowError:
    csv.field_size_limit((1 << (sizeof(c_long) * 8 - 1)) - 1)


def parse(raw):
    try:
        stream = io.StringIO(raw.decode("utf-8-sig"), newline="")
        reader = csv.reader(stream, strict=True)
        headers = [name.strip() for name in next(reader, [])]
        if not headers or any(not h for h in headers):
            raise ValueError("Provide a name for every column.")
        if len(set(headers)) != len(headers):
            raise ValueError("Give each column a different name.")
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(headers):
                raise ValueError(f"Record {len(rows) + 1} has {len(row)} fields. Expected {len(headers)}.")
            rows.append(row)
        if not rows:
            raise ValueError("Include at least one data record after the header.")
        return headers, rows
    except (UnicodeError, csv.Error) as exc:
        raise ValueError("Use a UTF-8, comma-separated CSV with correctly quoted fields.") from exc


def issues(rows, rules):
    errors = {}
    for col, active in enumerate(rules):
        values = [row[col].strip() for row in rows]
        counts = Counter(values) if "unique" in active else {}
        for row, value in enumerate(values):
            reasons = []
            if not value and "required" in active:
                reasons.append("Value required")
            if value and counts.get(value, 0) > 1:
                reasons.append("Duplicate value")
            if value and "email" in active:
                try:
                    validate_email(value)
                except ValidationError:
                    reasons.append("Invalid email")
            if value and "number" in active:
                try:
                    if not Decimal(value).is_finite():
                        raise InvalidOperation
                except InvalidOperation:
                    reasons.append("Invalid number")
            if reasons:
                errors[row, col] = ", ".join(reasons)
    return errors
