from pathlib import Path

import pandas as pd

from research_data_cleaner.cleaner import clean_dataset, standardize_column_names


def test_standardize_column_names():
    dataframe = pd.DataFrame(
        {
            "Participant ID": [1],
            "Pre-Score": [88],
            " Cohort ": ["A"],
        }
    )

    cleaned = standardize_column_names(dataframe)

    assert list(cleaned.columns) == ["participant_id", "pre_score", "cohort"]


def test_clean_dataset_removes_duplicates_and_reports_missing_values(tmp_path: Path):
    source = tmp_path / "source.csv"
    output = tmp_path / "cleaned.csv"

    pd.DataFrame(
        {
            "Participant ID": ["P001", "P001", "P002"],
            "Age": [20, 20, None],
            "Cohort": ["A", "A", "B"],
        }
    ).to_csv(source, index=False)

    schema = {
        "required_columns": {
            "participant_id": "string",
            "age": "integer",
            "cohort": "string",
        }
    }

    result = clean_dataset(source, output, schema=schema)

    assert output.exists()
    assert result.rows_before == 3
    assert result.rows_after == 2
    assert result.duplicates_removed == 1
    assert result.missing_values["age"] == 1
    assert result.missing_required_columns == []


def test_type_validation_detects_bad_values(tmp_path: Path):
    source = tmp_path / "source.csv"
    output = tmp_path / "cleaned.csv"

    pd.DataFrame(
        {
            "participant_id": ["P001", "P002"],
            "age": ["twenty", "21"],
        }
    ).to_csv(source, index=False)

    schema = {
        "required_columns": {
            "participant_id": "string",
            "age": "integer",
        }
    }

    result = clean_dataset(source, output, schema=schema)

    assert "age" in result.type_issues
    assert "row 2" in result.type_issues["age"]
