"""Convert between a Walmart or Sam's Club barcode and its TC number."""

CODE39 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-. $/%+"
BASE = 770703657979556619143070  # 24 digits


def _convert_barcode_to_number(barcode: str) -> int:
    # Treat the barcode as a base 43 number and convert it to base 10.
    number = 0
    for character in barcode:
        number = number * len(CODE39) + CODE39.index(character)
    return number


def _convert_number_to_barcode(number: int) -> str:
    # Convert the decimal number back to base 43.
    barcode = ""
    while number > 0:
        number, remainder = divmod(number, len(CODE39))
        barcode += CODE39[remainder]
    return barcode[::-1]


def get_TC_from_barcode(barcode: str) -> str:
    """Return the TC number, including any leading zeros."""
    if not isinstance(barcode, str):
        raise TypeError("Barcode must be a string.")
    if len(barcode) != 16:
        raise ValueError("Barcode must be 16 characters long.")
    if any(character not in CODE39 for character in barcode):
        raise ValueError("Barcode contains an invalid Code 39 character.")

    barcode_number = _convert_barcode_to_number(barcode) - BASE

    # The first two digits tell us how long the TC number should be.
    header, number = divmod(barcode_number, 10 ** 24)
    num_digits = header - 31
    if not len(str(number)) <= num_digits <= 24:
        raise ValueError("Invalid TC length in barcode.")

    return str(number).zfill(num_digits)


def get_barcode_from_TC(TC: str) -> str:
    """Return the 16 characters a barcode scanner would read."""
    if not isinstance(TC, str):
        raise TypeError("TC number must be a string.")
    if not TC.isascii() or not TC.isdigit() or len(TC) > 24:
        raise ValueError("TC must contain 1 to 24 decimal digits.")

    # Create the base barcode number from the length of the TC number.
    barcode_base = (31 + len(TC)) * 10 ** 24 + BASE
    barcode_number = barcode_base + int(TC)
    return _convert_number_to_barcode(barcode_number)


# Keep the original function names working for existing scripts.
getTC = get_TC_from_barcode
getBarcode = get_barcode_from_TC
