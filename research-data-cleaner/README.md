# Research Data Cleaner

A lightweight Python command-line tool for cleaning and validating research datasets in CSV or Excel format.

This project demonstrates practical research software support: readable Python, modular design, data validation, reproducible workflows, documentation, and test coverage.

## What it does

`research-data-cleaner` helps researchers quickly inspect and prepare tabular datasets by:

- Loading `.csv`, `.xlsx`, or `.xls` files
- Detecting missing values
- Validating expected column types
- Standardizing column names
- Removing duplicate rows
- Exporting cleaned data
- Generating a human-readable Markdown report
- Generating a machine-readable JSON report

## Why this project matters

Research software often begins as one-off scripts. This project shows how a messy data-cleaning task can be turned into a reusable, documented, testable workflow.

## Project structure

```text
research-data-cleaner/
├── src/
│   └── research_data_cleaner/
│       ├── __init__.py
│       ├── cleaner.py
│       ├── cli.py
│       ├── config.py
│       └── reporting.py
├── tests/
│   └── test_cleaner.py
├── examples/
│   ├── sample_data/
│   │   ├── participants.csv
│   │   └── schema.json
│   └── output/
├── pyproject.toml
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/research-data-cleaner.git
cd research-data-cleaner
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

```bash
# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
pip install -e .
```

## Quick start

Run the cleaner against the included sample dataset:

```bash
research-data-cleaner \
  --input examples/sample_data/participants.csv \
  --schema examples/sample_data/schema.json \
  --output examples/output/participants_cleaned.csv \
  --report examples/output/participants_report.md \
  --json-report examples/output/participants_report.json
```

You can also run it as a module:

```bash
python -m research_data_cleaner.cli \
  --input examples/sample_data/participants.csv \
  --schema examples/sample_data/schema.json \
  --output examples/output/participants_cleaned.csv \
  --report examples/output/participants_report.md
```

## Example schema

The schema file defines expected columns and data types.

```json
{
  "required_columns": {
    "participant_id": "string",
    "age": "integer",
    "cohort": "string",
    "pre_score": "float",
    "post_score": "float"
  }
}
```

Supported schema types:

- `string`
- `integer`
- `float`
- `boolean`
- `datetime`

## Example output report

The Markdown report includes:

- Dataset dimensions before and after cleaning
- Duplicate-row count
- Missing-value summary
- Type validation issues
- Columns found
- Columns missing from the expected schema

## Development

Run tests:

```bash
pytest
```

Run linting/formatting if installed:

```bash
python -m compileall src tests
```

## Design choices

This tool intentionally favors clarity over complexity. It uses `pandas` for reliable tabular data handling and separates the project into small modules:

- `cleaner.py`: core cleaning and validation logic
- `config.py`: schema loading and validation
- `reporting.py`: Markdown and JSON report generation
- `cli.py`: command-line interface

## Possible future improvements

- Add support for multiple input files
- Add YAML schema support
- Add custom validation rules
- Add command-line profiling for large datasets
- Add automated charts for missing values
- Add GitHub Actions for CI testing

## License

MIT License.
