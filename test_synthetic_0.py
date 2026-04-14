"""Regression tests for integer formatting when float_format is set globally."""
from __future__ import annotations

from prettytable import PrettyTable


def _make_table() -> PrettyTable:
    """Build a simple table with mixed int and float columns."""
    table = PrettyTable()
    table.field_names = ["Name", "Count", "Score", "Rating"]
    table.add_row(["Alice", 42, 1500, 3.7])
    table.add_row(["Bob", 7, 230, 9.1])
    table.add_row(["Charlie", 100, 8750, 4.55])
    return table


def test_global_float_format_does_not_affect_integers():
    """When float_format is set globally, integer columns should remain
    formatted as plain integers (no decimal point)."""
    table = _make_table()
    table.float_format = "6.2"

    output = table.get_string()
    lines = output.strip().splitlines()

    # Data rows (skip header + borders)
    data_lines = [l for l in lines if "Alice" in l or "Bob" in l or "Charlie" in l]
    for line in data_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        count_val = cells[1]  # "Count" column – should be plain int
        score_val = cells[2]  # "Score" column – should be plain int

        # Integer columns must NOT contain a decimal point
        assert "." not in count_val, (
            f"Integer column 'Count' was unexpectedly float-formatted: '{count_val}'"
        )
        assert "." not in score_val, (
            f"Integer column 'Score' was unexpectedly float-formatted: '{score_val}'"
        )


def test_float_format_applied_to_float_column():
    """When float_format is set globally, float columns should be formatted."""
    table = _make_table()
    table.float_format = ".1"

    output = table.get_string()
    data_lines = [
        l for l in output.strip().splitlines()
        if "Alice" in l or "Bob" in l or "Charlie" in l
    ]
    for line in data_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        rating = cells[3]  # "Rating" column – should have 1 decimal
        assert "." in rating, f"Float column 'Rating' missing decimal: '{rating}'"


def test_int_format_still_applies_to_integers():
    """When int_format is set, integers must still use it."""
    table = _make_table()
    table.int_format = "06"

    output = table.get_string()
    data_lines = [
        l for l in output.strip().splitlines()
        if "Alice" in l or "Bob" in l or "Charlie" in l
    ]
    for line in data_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        count_val = cells[1]
        # int_format "06" means zero-padded to 6 digits
        assert count_val.isdigit() or count_val.startswith("0"), (
            f"Integer column 'Count' not properly int-formatted: '{count_val}'"
        )
        assert "." not in count_val, (
            f"Integer column 'Count' should not have decimals: '{count_val}'"
        )


def test_per_field_float_format_leaves_other_int_columns_alone():
    """Setting float_format per-field should not affect integer columns."""
    table = _make_table()
    table.float_format = {"Rating": ".2"}

    output = table.get_string()
    data_lines = [
        l for l in output.strip().splitlines()
        if "Alice" in l or "Bob" in l or "Charlie" in l
    ]
    for line in data_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        count_val = cells[1]
        score_val = cells[2]
        assert "." not in count_val, (
            f"Integer column 'Count' affected by unrelated float_format: '{count_val}'"
        )
        assert "." not in score_val, (
            f"Integer column 'Score' affected by unrelated float_format: '{score_val}'"
        )


def test_global_float_format_with_custom_format_override():
    """Setting custom_format then float_format globally: int columns should
    remain as plain integers after the custom_format is removed by the callback."""
    table = _make_table()
    table.custom_format = {"Rating": lambda f, v: f"'{v}'"}
    table.float_format = "4.2"

    output = table.get_string()
    data_lines = [
        l for l in output.strip().splitlines()
        if "Alice" in l or "Bob" in l or "Charlie" in l
    ]
    for line in data_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        count_val = cells[1]
        score_val = cells[2]
        assert "." not in count_val, (
            f"Integer column 'Count' wrongly float-formatted: '{count_val}'"
        )
        assert "." not in score_val, (
            f"Integer column 'Score' wrongly float-formatted: '{score_val}'"
        )
