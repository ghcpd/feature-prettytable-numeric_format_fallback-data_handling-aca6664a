from __future__ import annotations

import argparse
import io
import sys

from prettytable import PrettyTable, TableStyle, from_csv
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

STYLE_MAP: dict[str, TableStyle] = {
    style.name.lower(): style for style in TableStyle
}

FORMAT_CHOICES = ("text", "html", "json", "csv", "latex", "mediawiki", "rst")


def _build_demo_table() -> PrettyTable:
    """Construct the built-in demo table with Australian city data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def _build_table_from_csv(fp: io.TextIOBase, delimiter: str | None = None) -> PrettyTable:
    """Read CSV data from a file-like object and return a PrettyTable."""
    kwargs: dict[str, str] = {}
    if delimiter is not None:
        kwargs["delimiter"] = delimiter
    return from_csv(fp, **kwargs)


def _apply_style(table: PrettyTable, style_name: str) -> None:
    """Apply a named style to the table."""
    style = STYLE_MAP.get(style_name.lower())
    if style is None:
        valid = ", ".join(sorted(STYLE_MAP))
        msg = f"Unknown style '{style_name}'. Valid styles: {valid}"
        raise ValueError(msg)
    table.set_style(style)


def _apply_alignment(table: PrettyTable, align: str) -> None:
    """Set column alignment for all columns."""
    valid_alignments = ("l", "c", "r")
    if align not in valid_alignments:
        msg = f"Invalid alignment '{align}'. Must be one of: {', '.join(valid_alignments)}"
        raise ValueError(msg)
    table.align = align


def _apply_sort(table: PrettyTable, sort_field: str) -> None:
    """Set the sort field on the table."""
    if sort_field not in table.field_names:
        valid = ", ".join(table.field_names)
        msg = f"Unknown field '{sort_field}'. Valid fields: {valid}"
        raise ValueError(msg)
    table.sortby = sort_field


def _compute_column_summary(table: PrettyTable) -> PrettyTable:
    """Return a new table containing summary statistics for numeric columns.

    Computes sum, mean, min, and max for each column that contains at least
    one numeric value.  Non-numeric columns are left blank in the summary.
    """
    summary = PrettyTable()
    summary.field_names = ["Statistic"] + list(table.field_names)
    summary.align = "r"
    summary.float_format = ".2"

    rows = table.rows
    if not rows:
        return summary

    num_cols = len(table.field_names)
    col_values: list[list[int | float]] = [[] for _ in range(num_cols)]

    for row in rows:
        for i, val in enumerate(row):
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                col_values[i].append(val)

    stat_funcs: list[tuple[str, object]] = [
        ("Sum", sum),
        ("Mean", lambda vs: sum(vs) / len(vs)),
        ("Min", min),
        ("Max", max),
    ]

    for label, func in stat_funcs:
        stat_row: list[object] = [label]
        for vals in col_values:
            if vals:
                stat_row.append(func(vals))
            else:
                stat_row.append("")
        summary.add_row(stat_row)

    return summary


def _run_demo() -> None:
    """Run the built-in demo showing all styles and themes."""
    table = _build_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def _build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the prettytable CLI."""
    parser = argparse.ArgumentParser(
        prog="python -m prettytable",
        description=(
            "Display tabular data in the terminal. "
            "Without arguments, runs a demo of all available styles and themes."
        ),
    )
    parser.add_argument(
        "--input",
        "-i",
        metavar="FILE",
        help="Read CSV data from FILE (use '-' for stdin).",
    )
    parser.add_argument(
        "--delimiter",
        "-d",
        metavar="CHAR",
        help="Delimiter character for CSV input (default: auto-detect).",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=FORMAT_CHOICES,
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--style",
        "-s",
        metavar="STYLE",
        help=(
            "Table style to apply. "
            f"Choices: {', '.join(sorted(STYLE_MAP))}."
        ),
    )
    parser.add_argument(
        "--align",
        "-a",
        choices=("l", "c", "r"),
        help="Column alignment: l(eft), c(entre), r(ight).",
    )
    parser.add_argument(
        "--sort",
        metavar="FIELD",
        help="Sort rows by FIELD name.",
    )
    parser.add_argument(
        "--fields",
        metavar="FIELD",
        nargs="+",
        help="Only display the listed fields.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show a summary table with statistics for numeric columns.",
    )
    parser.add_argument(
        "--title",
        metavar="TITLE",
        help="Add a title above the table.",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        help="Suppress the header row.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the built-in demo (ignores other options).",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    """Entry point for the prettytable CLI."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    # Demo mode: run the full style/theme showcase
    if args.demo or (args.input is None and not sys.stdin.isatty()):
        if args.demo or args.input is None:
            _run_demo()
            return

    # Build the table from input
    if args.input is None:
        # No explicit input and stdin is a tty → demo mode
        _run_demo()
        return

    if args.input == "-":
        fp = sys.stdin
    else:
        fp = open(args.input)

    try:
        table = _build_table_from_csv(fp, delimiter=args.delimiter)
    finally:
        if fp is not sys.stdin:
            fp.close()

    # Apply formatting options
    if args.style:
        _apply_style(table, args.style)

    if args.align:
        _apply_alignment(table, args.align)

    if args.sort:
        _apply_sort(table, args.sort)

    if args.title:
        table.title = args.title

    kwargs: dict[str, object] = {}
    if args.fields:
        kwargs["fields"] = args.fields
    if args.no_header:
        kwargs["header"] = False

    # Output
    print(table.get_formatted_string(args.format, **kwargs))

    # Summary statistics
    if args.summary:
        print()
        summary = _compute_column_summary(table)
        summary.title = "Column Statistics"
        print(summary.get_formatted_string(args.format))


if __name__ == "__main__":
    main()
