"""Schema loading and validation helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


SUPPORTED_TYPES = {"string", "integer", "float", "boolean", "datetime"}


def load_schema(schema_path: str | Path | None) -> dict[str, Any]:
    """Load a JSON schema file.

    Parameters
    ----------
    schema_path:
        Path to a JSON file. If None, returns an empty schema.

    Returns
    -------
    dict
        Parsed schema configuration.

    Raises
    ------
    ValueError
        If the schema contains unsupported data types.
    """
    if schema_path is None:
        return {"required_columns": {}}

    path = Path(schema_path)
    with path.open("r", encoding="utf-8") as file:
        schema = json.load(file)

    required_columns = schema.get("required_columns", {})
    unsupported = {
        dtype for dtype in required_columns.values() if dtype not in SUPPORTED_TYPES
    }

    if unsupported:
        raise ValueError(
            f"Unsupported schema types: {sorted(unsupported)}. "
            f"Supported types: {sorted(SUPPORTED_TYPES)}"
        )

    return schema
