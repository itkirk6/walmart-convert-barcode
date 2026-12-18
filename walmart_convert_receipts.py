"""Convert between a Walmart or Sam's Club TC number and its receipt data."""

from calendar import isleap
from datetime import date, timedelta
from decimal import Decimal

# Read from right to left. Digit 0 is the ones place of each field.
FIELDS = [
    {"id": "store", "digit": 2},
    {"id": "total", "digit": 2},
    {"id": "store", "digit": 3},
    {"id": "te", "digit": 0},
    {"id": "total", "digit": 1},
    {"id": "store", "digit": 1},
    {"id": "total", "digit": 0},
    {"id": "year", "digit": 0},
    {"id": "store", "digit": 0},
    {"id": "te", "digit": 1},
    {"id": "tr", "digit": 3},
    {"id": "day", "digit": 2},
    {"id": "tr", "digit": 2},
    {"id": "day", "digit": 1},
    {"id": "tr", "digit": 1},
    {"id": "year", "digit": 1},
    {"id": "total", "digit": 3},
    {"id": "day", "digit": 0},
    {"id": "tr", "digit": 0},
    {"id": "total", "digit": 4},
    {"id": "total", "digit": 5},
    {"id": "total", "digit": 6},
]

WHEEL = "8642013597"
WHEEL_MAP = {x: i for i, x in enumerate(WHEEL)}


def _get_date_from_day_of_year(year: int, day_of_year: int):
    year += 2000
    if not 1 <= day_of_year <= (366 if isleap(year) else 365):
        raise ValueError("Invalid day of year in TC.")

    date_obj = date(year, 1, 1) + timedelta(days=day_of_year - 1)
    return date_obj.month, date_obj.day


def _get_day_of_year(year: int, month: int, day: int) -> int:
    return date(2000 + year, month, day).timetuple().tm_yday


def _get_checksum(digits: str) -> int:
    # Multiply the ASCII values by 1, 2, 1, 2, etc. starting at the left.
    checksum = 0

    for i, digit in enumerate(digits):
        weight = 1 if i % 2 == 0 else 2
        checksum += ord(digit) * weight

    return checksum % 10


def _get_digit(value: int, position: int) -> int:
    return (value // (10 ** position)) % 10


def get_data_from_TC(TC: str) -> dict:
    """Return the store, total, TE, year, TR, day and month as strings."""
    if not isinstance(TC, str):
        raise TypeError("TC must be a string.")

    if not TC.isascii() or not TC.isdigit():
        raise ValueError("TC must contain only decimal digits.")

    if not 17 <= len(TC) <= len(FIELDS) + 1:
        raise ValueError("Unsupported TC length.")

    # The fourth digit tells us how far to move back on the wheel.
    checksum = int(TC[3])
    encoded_digits = TC[:3] + TC[4:]

    digits = "".join(
        str((WHEEL_MAP[c] - checksum) % 10)
        for c in encoded_digits
    )

    if _get_checksum(digits) != checksum:
        raise ValueError("Invalid TC checksum.")

    # Put the digits back into their original fields.
    receipt_info = {
        "store": 0,
        "total": 0,
        "te": 0,
        "year": 0,
        "tr": 0,
        "day": 0,
    }

    for i, digit in enumerate(reversed(digits)):
        field = FIELDS[i]
        receipt_info[field["id"]] += int(digit) * 10 ** field["digit"]

    month, day = _get_date_from_day_of_year(receipt_info["year"], receipt_info["day"])
    receipt_info["month"] = month
    receipt_info["day"] = day

    receipt_info = {key: str(value) for key, value in receipt_info.items()}
    cents = receipt_info["total"].zfill(3)
    receipt_info["total"] = cents[:-2] + "." + cents[-2:]

    return receipt_info


def get_TC_from_data(store, total, te, year, tr, day, month) -> str:
    """Return the TC number from the same fields that get_data_from_TC returns."""
    cents = Decimal(str(total)) * 100

    if not cents.is_finite() or not 0 <= cents <= 9_999_999:
        raise ValueError("Total must be between 0.00 and 99999.99.")
    if cents != cents.to_integral_value():
        raise ValueError("Total cannot have more than two decimal places.")

    year = int(year)
    if 2000 <= year <= 2099:
        year -= 2000
    if not 0 <= year <= 99:
        raise ValueError("Use a two-digit year or a year from 2000 to 2099.")

    receipt_info = {
        "store": int(store),
        "total": int(cents),
        "te": int(te),
        "year": year,
        "tr": int(tr),
        "day": _get_day_of_year(year, int(month), int(day)),
    }

    for key, width in (("store", 4), ("te", 2), ("tr", 4)):
        if not 0 <= receipt_info[key] < 10 ** width:
            raise ValueError(f"{key} must fit in {width} digits.")

    # Pack the digits in the same order we used to read them.
    digits = ""

    for field in FIELDS:
        value = receipt_info[field["id"]]
        digit = _get_digit(value, field["digit"])
        digits += str(digit)

    digits = digits[::-1].lstrip("0")
    if len(digits) < 16:
        raise ValueError("These fields produce an unsupported TC length.")
    checksum = _get_checksum(digits)

    # Move forward on the wheel by the checksum.
    TC = ""

    for digit in digits:
        index = (int(digit) + checksum) % 10
        TC += WHEEL[index]

    # Insert the checksum fourth from the left.
    TC = TC[:3] + str(checksum) + TC[3:]

    return TC
