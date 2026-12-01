from unicode_rbnf import RbnfEngine


def test_russian_thousands_agreement():
    engine = RbnfEngine.for_language("ru")

    assert engine.format_number(1000).text == "одна тысяча"
    assert engine.format_number(2000).text == "две тысячи"
    assert engine.format_number(5000).text == "пять тысяч"

    # The teens take the "many" form even though they end in 1-4.
    assert engine.format_number(11000).text == "одиннадцать тысяч"
    assert engine.format_number(12000).text == "двенадцать тысяч"
    assert engine.format_number(13000).text == "тринадцать тысяч"
    assert engine.format_number(111000).text == "сто одиннадцать тысяч"
    assert engine.format_number(112000).text == "сто двенадцать тысяч"

    # Past the teens the final digit decides again.
    assert engine.format_number(21000).text == "двадцать одна тысяча"
    assert engine.format_number(22000).text == "двадцать две тысячи"
    assert engine.format_number(25000).text == "двадцать пять тысяч"


def test_russian_ordinal_thousands_rollback():
    """ICU rolls back to the ordinal rule for even thousands.

    A number like 11000 has no exact rule, so the lookup lands on the 5001
    remainder rule ("... тысяч"). Because 11000 is an even multiple of that
    rule's divisor (1000) and the rule's base value is not, ICU steps back to
    the 5000 rule, whose ordinal stem is "...тысячный". Without the rollback the
    cardinal remainder form is used and the ordinal "н" is missing.
    """
    engine = RbnfEngine.for_language("ru")

    def ordinal(number: int) -> str:
        return engine.format_number(
            number, ruleset_names=["spellout-ordinal-masculine"]
        ).text

    # Expected values from ICU 76
    assert ordinal(3000) == "трехтысячный"
    assert ordinal(11000) == "одиннадцатитысячный"
    assert ordinal(21000) == "двадцатиоднотысячный"

    # Not an even multiple of 1000, so no rollback
    assert ordinal(5001) == "пять тысяч первый"


def test_russian_millions_agreement():
    engine = RbnfEngine.for_language("ru")

    assert engine.format_number(1000000).text == "один миллион"
    assert engine.format_number(2000000).text == "два миллиона"
    assert engine.format_number(5000000).text == "пять миллионов"


def test_russian_fractions():
    """Decimals are spoken as a fraction: "one whole and five tenths"."""
    engine = RbnfEngine.for_language("ru")

    assert engine.format_number(1.5).text == "одна целая пять десятых"
    assert engine.format_number(2.5).text == "две целых пять десятых"
    assert engine.format_number(1.25).text == "одна целая двадцать пять сотых"
    assert engine.format_number(0.1).text == "одна десятая"

    # The whole part is optional, so zero is left out
    assert engine.format_number(0.5).text == "пять десятых"
    assert engine.format_number(0.05).text == "пять сотых"

    assert engine.format_number(-1.5).text == "минус одна целая пять десятых"
    assert (
        engine.format_number(
            1.5, ruleset_names=["spellout-cardinal-feminine-genitive"]
        ).text
        == "одной целой пяти десятых"
    )
