# walmart-convert-barcode

This nifty piece of code takes the little barcode under the TC number on a Walmart or Sam's Club receipt and converts it to the TC number. You can also get the store, register, transaction number, date and total from the TC number.

You can do the whole thing in reverse, too. Start with the receipt data, get the TC number, then convert it to the barcode.

## Usage/Examples

Put `walmart_convert_barcode.py` and `walmart_convert_receipts.py` in the same folder as your Python script. Both use only the Python standard library.

Keep the TC number as a string so you don't lose any leading zeros. A space in a barcode counts as one of the 16 characters.

### Get the receipt data from a barcode

```python
from walmart_convert_barcode import get_TC_from_barcode
from walmart_convert_receipts import get_data_from_TC

barcode_data = "F+6T1V CH-KW3X2F"  # keep the space
TC = get_TC_from_barcode(barcode_data)
# returns '6869975730202441866'

data = get_data_from_TC(TC)
# returns {'store': '1234', 'total': '12.34', 'te': '56', 'year': '25',
#          'tr': '7890', 'day': '2', 'month': '1'}
```

### Convert the barcode to the TC number

```python
from walmart_convert_barcode import get_TC_from_barcode

barcode_data = "G$XCMEQE8$/AOH/D"
# this is an example of what scanning a barcode will yield

TC = get_TC_from_barcode(barcode_data)
# returns '1154123136508830806387'
```

### Convert the TC number to a barcode

```python
from walmart_convert_barcode import get_barcode_from_TC

TC = "3375305354916651614568"
# this is an example of a real-life TC number - these vary in length

barcode_data = get_barcode_from_TC(TC)
# returns 'G$YP4MK/C6J338NM'
```

### Get the TC number from the receipt data

Use the store (ST#), register (TE#) and transaction number (TR#) from the top of the receipt. Here's the made-up receipt from the first example, dated January 2, 2025.

```python
from walmart_convert_receipts import get_TC_from_data

TC = get_TC_from_data(
    store="1234", te="56", tr="7890",
    month="1", day="2", year="25", total="12.34"
)
# returns '6869975730202441866'
```

If you already have the dictionary from `get_data_from_TC`, you can pass it right back in with `get_TC_from_data(**data)`.

## How it works

- [How a TC number maps to a Walmart barcode](barcode.md)
- [How a TC number maps to receipt data](receipt_data.md)
