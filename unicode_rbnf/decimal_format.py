"""Handle decimal formatting.

See: https://unicode-org.github.io/icu-docs/apidoc/released/icu4c/classicu_1_1DecimalFormat.html
"""

from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from typing import Optional, Tuple, Union


def _grouping_sizes(integer_pattern: str) -> Optional[Tuple[int, int]]:
    """Return (primary, secondary) grouping sizes from an integer pattern.

    The primary size is the number of digits after the last comma; the
    secondary size is the number of digits between the last two commas, or
    the primary size if there is only one comma. For example, "#,##0" is
    (3, 3) and the Indian "#,##,##0" is (3, 2).
    """
    groups = integer_pattern.split(",")
    if len(groups) < 2:
        return None

    primary = len(groups[-1])
    secondary = len(groups[-2]) if len(groups) > 2 else primary
    if (primary < 1) or (secondary < 1):
        return None

    return primary, secondary


def _apply_grouping(digits: str, primary: int, secondary: int) -> str:
    """Insert grouping commas into a string of digits (with optional sign)."""
    sign = ""
    if digits and (digits[0] in "+-"):
        sign, digits = digits[0], digits[1:]

    if len(digits) <= primary:
        return sign + digits

    groups = [digits[-primary:]]
    digits = digits[:-primary]
    while digits:
        groups.append(digits[-secondary:])
        digits = digits[:-secondary]

    return sign + ",".join(reversed(groups))


def _round_half_even(
    value: Union[int, float, str, Decimal], fraction_digits: int
) -> str:
    """Round to a fixed number of decimal places, as a plain digit string.

    Like ICU, a float is rounded by its shortest decimal form (what repr()
    shows) with round-half-even, so 0.05 rounds to 0.0 and 0.15 to 0.2.
    Formatting the binary float directly would round its exact value instead
    (0.05 is stored as 0.05000000000000000277, which rounds up to 0.1).
    """
    dec_value = value if isinstance(value, Decimal) else Decimal(str(value))
    if not dec_value.is_finite():
        # Keep float's "inf"/"nan" spelling
        return f"{{:.{fraction_digits}f}}".format(float(dec_value))

    with localcontext() as ctx:
        # Enough precision for every integer digit plus the fraction, so large
        # numbers (e.g. 10**30) are never rounded in their integer part.
        ctx.prec = max(ctx.prec, dec_value.adjusted() + fraction_digits + 2)
        rounded = dec_value.quantize(
            Decimal(1).scaleb(-fraction_digits), rounding=ROUND_HALF_EVEN
        )

    return format(rounded, "f")


def format_decimal(value: Union[int, float, str, Decimal], pattern: str) -> str:
    """Format a number according to a simplified ICU DecimalFormat pattern."""
    # Split the pattern into integer and fractional parts
    if "." in pattern:
        integer_part, fractional_part = pattern.split(".")
    else:
        integer_part, fractional_part = pattern, ""

    # Determine grouping (e.g., thousands or Indian lakh/crore separators)
    grouping = _grouping_sizes(integer_part)
    min_integer_digits = integer_part.replace(",", "").count("0")

    # Determine the number of decimal places
    min_fraction_digits = fractional_part.count("0")
    max_fraction_digits = len(fractional_part)

    # Round the number to the maximum fractional digits
    rounded_value = _round_half_even(value, max_fraction_digits)

    # Split the rounded value into integer and fractional parts
    if fractional_part:
        integer_value, fractional_value = rounded_value.split(".")
        fractional_value = fractional_value[:max_fraction_digits].rstrip("0")
    else:
        integer_value, fractional_value = rounded_value, ""

    # Apply integer padding
    if len(integer_value) < min_integer_digits:
        integer_value = integer_value.zfill(min_integer_digits)

    # Apply grouping
    if grouping:
        integer_value = _apply_grouping(integer_value, *grouping)

    # Combine integer and fractional parts. A "0" in the pattern's fractional
    # part is a required digit; a "#" is optional and only shown when non-zero.
    # So "#,##0.#" keeps the ".5" of 1.5 but drops the fraction of 1.0, while
    # "#,##0.0" always keeps one place (1.0 -> "1.0").
    if min_fraction_digits > 0:
        fractional_value = fractional_value.ljust(min_fraction_digits, "0")

    if fractional_value:
        formatted_number = f"{integer_value}.{fractional_value}"
    else:
        formatted_number = integer_value

    return formatted_number
