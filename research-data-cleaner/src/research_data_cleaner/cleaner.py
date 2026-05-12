"""Core data-cleaning and validation logic."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass
class CleaningResult:
    """Structured summary of a cleaning operation."""

    input_path: str
    output_path: str
    rows_before: int
    rows_after: int
    columns_before: int
    columns_after: int
    duplicates_removed: int
    missing_values: dict[str, int]
    missing_required_columns: list[str]
    type_issues: dict[str, list[str]]
    columns: list[str]

    def to_dict(self) -> dict[str, Any]:
        """Return result as a serializable dictionary."""
        return asdict(self)


def load_dataset(input_path: str | Path) -> pd.DataFrame:
    """Load a CSV or Excel dataset into a DataFrame."""
    path = Path(input_path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(path)

    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)

    raise ValueError("Unsupported file type. Use .csv, .xlsx, or .xls.")


def standardize_column_names(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with normalized snake_case column names."""
    cleaned = dataframe.copy()
    cleaned.columns = [
        str(column).strip().lower().replace(" ", "_").replace("-", "_")
        for column in cleaned.columns
    ]
    return cleaned


def validate_required_columns(
    dataframe: pd.DataFrame, required_columns: dict[str, str]
) -> list[str]:
    """Return required columns that are missing from the dataset."""
    return [column for column in required_columns if column not in dataframe.columns]


def validate_column_types(
    dataframe: pd.DataFrame, required_columns: dict[str, str]
) -> dict[str, list[str]]:
    """Validate column values against expected simple data types.

    The function reports rows that cannot be converted to the expected type.
    Row numbers are one-based and include the header row offset, matching
    spreadsheet-style row references.
    """
    issues: dict[str, list[str]] = {}

    for column, expected_type in required_columns.items():
        if column not in dataframe.columns:
            continue

        series = dataframe[column].dropna()

        if expected_type == "string":
            continue

        if expected_type == "integer":
            converted = pd.to_numeric(series, errors="coerce")
            invalid = series[converted.isna()].index.tolist()
            non_integer = converted.dropna()[converted.dropna() % 1 != 0].index.tolist()
            bad_rows = sorted(set(invalid + non_integer))

        elif expected_type == "float":
            converted = pd.to_numeric(series, errors="coerce")
            bad_rows = series[converted.isna()].index.tolist()

        elif expected_type == "boolean":
            allowed = {"true", "false", "1", "0", "yes", "no", "y", "n"}
            bad_rows = [
                idx
                for idx, value in series.items()
                if str(value).strip().lower() not in allowed
            ]

        elif expected_type == "datetime":
            converted = pd.to_datetime(series, errors="coerce")
            bad_rows = series[converted.isna()].index.tolist()

        else:
            bad_rows = []

        if bad_rows:
            issues[column] = [f"row {idx + 2}" for idx in bad_rows]

    return issues


def clean_dataset(
    input_path: str | Path,
    output_path: str | Path,
    schema: dict[str, Any] | None = None,
    drop_duplicates: bool = True,
) -> CleaningResult:
    """Clean and validate a dataset, then write the cleaned file.

    Parameters
    ----------
    input_path:
        CSV or Excel source file.
    output_path:
        Destination file. Supports .csv, .xlsx, or .xls.
    schema:
        Optional dictionary containing required_columns.
    drop_duplicates:
        Whether to remove duplicate rows.

    Returns
    -------
    CleaningResult
        A structured summary of the operation.
    """
    schema = schema or {"required_columns": {}}
    required_columns = schema.get("required_columns", {})

    dataframe = load_dataset(input_path)
    rows_before, columns_before = dataframe.shape

    cleaned = standardize_column_names(dataframe)

    duplicates_before = int(cleaned.duplicated().sum())
    if drop_duplicates:
        cleaned = cleaned.drop_duplicates()

    missing_values = {
        column: int(count)
        for column, count in cleaned.isna().sum().items()
        if int(count) > 0
    }

    missing_required_columns = validate_required_columns(cleaned, required_columns)
    type_issues = validate_column_types(cleaned, required_columns)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    if output.suffix.lower() == ".csv":
        cleaned.to_csv(output, index=False)
    elif output.suffix.lower() in {".xlsx", ".xls"}:
        cleaned.to_excel(output, index=False)
    else:
        raise ValueError("Unsupported output file type. Use .csv, .xlsx, or .xls.")

    rows_after, columns_after = cleaned.shape

    return CleaningResult(
        input_path=str(input_path),
        output_path=str(output_path),
        rows_before=rows_before,
        rows_after=rows_after,
        columns_before=columns_before,
        columns_after=columns_after,
        duplicates_removed=duplicates_before if drop_duplicates else 0,
        missing_values=missing_values,
        missing_required_columns=missing_required_columns,
        type_issues=type_issues,
        columns=list(cleaned.columns),
    )
