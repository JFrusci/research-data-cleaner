"""Command-line interface for Research Data Cleaner."""

from __future__ import annotations

import argparse
import sys

from research_data_cleaner.cleaner import clean_dataset
from research_data_cleaner.config import load_schema
from research_data_cleaner.reporting import write_json_report, write_markdown_report


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="research-data-cleaner",
        description="Clean and validate CSV or Excel research datasets.",
    )
    parser.add_argument("--input", required=True, help="Path to input CSV/Excel file.")
    parser.add_argument("--output", required=True, help="Path for cleaned output file.")
    parser.add_argument(
        "--schema",
        default=None,
        help="Optional JSON schema defining expected columns and types.",
    )
    parser.add_argument(
        "--report",
        default=None,
        help="Optional path for Markdown cleaning report.",
    )
    parser.add_argument(
        "--json-report",
        default=None,
        help="Optional path for JSON cleaning report.",
    )
    parser.add_argument(
        "--keep-duplicates",
        action="store_true",
        help="Keep duplicate rows instead of removing them.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        schema = load_schema(args.schema)
        result = clean_dataset(
            input_path=args.input,
            output_path=args.output,
            schema=schema,
            drop_duplicates=not args.keep_duplicates,
        )

        if args.report:
            write_markdown_report(result, args.report)

        if args.json_report:
            write_json_report(result, args.json_report)

    except Exception as error:  # pragma: no cover
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Cleaned dataset written to: {args.output}")
    if args.report:
        print(f"Markdown report written to: {args.report}")
    if args.json_report:
        print(f"JSON report written to: {args.json_report}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
