# How a TC number maps to receipt data

Say you scanned the barcode in the first [README example](README.md) and got
the TC number `6869975730202441866`. How do you get the information on the
receipt out of that number?

## Getting the data from the TC number

The fourth digit from the left is the checksum. In this case it's 9.
Take just that digit out and set it aside for a minute.

```text
TC number       686 9 975730202441866
without the 9   686975730202441866
```

Now picture the following 10 digits on a wheel. When you get to one end,
you just wrap around to the other end.

```text
position   0 1 2 3 4 5 6 7 8 9
digit      8 6 4 2 0 1 3 5 9 7
```

Remember the 9 we took out? That's how many places to move back on the wheel
for each digit. Moving back 9 places on a wheel with 10 positions is the same
as moving forward 1 place.

The first digit is 6. It's at position 1. Move back 9 places and you end up
at position 2. Write down the **position**, so the first number you write
down is 2. The next digit is 8, which starts at position 0 and ends up at 1.

Do this for all the digits and you get the following.

```text
without checksum   686975730202441866
positions          212908075454336122
```

Now start at the **right** of that second number. The first digit goes in the
hundreds place of the store number, the next digit goes in the hundreds place
of the total in cents, and so on.

Here's the order used in [walmart_convert_receipts.py](walmart_convert_receipts.py).
A 0 means the ones place, a 1 means the tens place, a 2 means the hundreds
place, etc. Read each row from left to right, starting with the top row.

```text
store 2   total 2   store 3   TE 0      total 1
store 1   total 0   year 0    store 0   TE 1
TR 3      day 2     TR 2      day 1     TR 1
year 1    total 3   day 0     TR 0      total 4
total 5   total 6
```

When you run out of digits, fill the remaining places with zeros.
For example, the four digits for the store come out in the order 2, 1, 3, 4.
Put them in their respective places and you get store 1234.

```text
ST#           1234
TE#             56
TR#           7890
year            25
day of year    002
total         1234 cents
```

The second day of 2025 is January 2, and 1234 cents is $12.34.

## Getting the TC number from the data

Start with those same numbers. Use the table above to take one digit at a
time out of each field. Here's what you get, including all the zeros.

```text
in table order       2216334545708092120000
reversed             0000212908075454336122
without extra zeros      212908075454336122
```

Only remove zeros from the left of the reversed number. Keep any zeros in
the final TC number.

Now we have to figure out what that fourth digit was. To do this, take the
ASCII value of each character, starting at the left. Multiply the first by 1,
the second by 2, the third by 1, the fourth by 2, etc. Add them all together.

For example, the ASCII value of "2" is 50 and the ASCII value of "1" is 49.

```text
digits       2    1    2    9    0    8   ...
ASCII       50   49   50   57   48   56   ...
multiply by  1    2    1    2    1    2   ...
add         50 + 98 + 50 + 114 + 48 + 112 + ... = 1399
```

The last digit of 1399 is 9. That's our checksum.

This time start at each position and move **forward** 9 places on the wheel.
For example, start at position 2, move forward 9 places and you end up at
position 1. The digit at position 1 is 6.

```text
positions          212908075454336122
digits on wheel    686975730202441866
```

Put the 9 back in as the fourth digit from the left and you get
`6869975730202441866`, the same TC number we started with.

The code checks the checksum when it reads a TC number. This can catch a
typing mistake, but a matching checksum alone can't tell you whether a
purchase took place.
