"""Narrow Polars column statistics to plain numbers.

`Series.sum()`, `.mean()` and `.min()` are typed as any Python literal, because the
column could hold dates or strings. The columns these helpers read are numeric by
contract; anything else is a broken input and fails loudly here.
"""

from decimal import Decimal


def as_float(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float | Decimal):
        raise TypeError(f"Expected a number, got {value!r}")
    return float(value)
