"""Report generation for cleaning results."""

from __future__ import annotations

import json
from pathlib import Path

from research_data_cleaner.cleaner import CleaningResult


def write_json_report(result: CleaningResult, output_path: str | Path) -> None:
    """Write a JSON report."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(result.to_dict(), file, indent=2)


def write_markdown_report(result: CleaningResult, output_path: str | Path) -> None:
    """Write a Markdown report for human review."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    missing_values = (
        "\n".join(
            f"- `{column}`: {count}"
            for column, count in result.missing_values.items()
        )
        if result.missing_values
        else "- None detected"
    )

    missing_required = (
        "\n".join(f"- `{column}`" for column in result.missing_required_columns)
        if result.missing_required_columns
        else "- None"
    )

    type_issues = []
    for column, rows in result.type_issues.items():
        type_issues.append(f"- `{column}`: {', '.join(rows)}")
    type_issues_text = "\n".join(type_issues) if type_issues else "- None detected"

    columns = "\n".join(f"- `{column}`" for column in result.columns)

    report = f"""# Research Data Cleaning Report

## Files

- Input: `{result.input_path}`
- Output: `{result.output_path}`

## Dataset Shape

| Metric | Value |
|---|---:|
| Rows before cleaning | {result.rows_before} |
| Rows after cleaning | {result.rows_after} |
| Columns before cleaning | {result.columns_before} |
| Columns after cleaning | {result.columns_after} |
| Duplicate rows removed | {result.duplicates_removed} |

## Missing Values

{missing_values}

## Missing Required Columns

{missing_required}

## Type Validation Issues

{type_issues_text}

## Columns Found

{columns}
"""

    path.write_text(report, encoding="utf-8")
