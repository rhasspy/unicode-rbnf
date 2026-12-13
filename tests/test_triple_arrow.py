"""Tests for >>> in a normal (non-fraction) rule.

ICU: ">>>" divides the number by the rule's divisor and formats the
remainder, but bypasses the normal rule-selection process and uses the rule
that precedes this one in the rule set. CLDR's Chinese, Japanese, Cantonese
and Akan year rulesets rely on this to speak every digit, including zeros.
"""

from unicode_rbnf import FormatPurpose, RbnfEngine


def test_zh_year_keeps_zero_digits() -> None:
    engine = RbnfEngine.for_language("zh")
    for number, expected in (
        (1000, "一〇〇〇"),
        (1905, "一九〇五"),
        (2001, "二〇〇一"),
        (2020, "二〇二〇"),
        (2024, "二〇二四"),
    ):
        assert engine.format_number(number, FormatPurpose.YEAR).text == expected


def test_ja_year_keeps_zero_digits() -> None:
    engine = RbnfEngine.for_language("ja")
    assert engine.format_number(2001, FormatPurpose.YEAR).text == "二〇〇一"


def test_ak_year_keeps_zero_digits() -> None:
    engine = RbnfEngine.for_language("ak")
    assert engine.format_number(2001, FormatPurpose.YEAR).text == "abien hwee hwee koro"


def test_triple_arrow_uses_preceding_rule() -> None:
    engine = RbnfEngine("en")
    engine.add_rule("0", "=%names=;", "digits")
    engine.add_rule("10", "<<>>>;", "digits")
    engine.add_rule("100", "<<>>>;", "digits")
    for value, text in (("0", "z"), ("1", "o"), ("2", "t")):
        engine.add_rule(value, f"{text};", "names")

    # Outputs match ICU's RuleBasedNumberFormat for the same rules. The
    # remainders of 100 (0), 101 (1) and 110 (10) go to the 10 rule, not to
    # the rule normal lookup would pick.
    for number, expected in ((100, "ozz"), (101, "ozo"), (110, "ooz"), (200, "tzz")):
        assert engine.format_number(number, ruleset_names=["digits"]).text == expected
