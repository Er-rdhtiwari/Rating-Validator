import json
from pathlib import Path
from typing import Any

import pandas as pd
from pydantic import BaseModel


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def model_dump_rows(rows: list[BaseModel]) -> list[dict[str, Any]]:
    return [row.model_dump() for row in rows]


def export_csv(rows: list[BaseModel] | list[dict[str, Any]], path: Path) -> None:
    ensure_parent(path)
    normalized = model_dump_rows(rows) if rows and isinstance(rows[0], BaseModel) else rows
    pd.DataFrame(normalized).to_csv(path, index=False)


def export_xlsx(rows: list[BaseModel] | list[dict[str, Any]], path: Path) -> None:
    ensure_parent(path)
    normalized = model_dump_rows(rows) if rows and isinstance(rows[0], BaseModel) else rows
    pd.DataFrame(normalized).to_excel(path, index=False)


def export_json(data: BaseModel | list[BaseModel] | dict[str, Any], path: Path) -> None:
    ensure_parent(path)
    if isinstance(data, BaseModel):
        payload = data.model_dump()
    elif isinstance(data, list) and data and isinstance(data[0], BaseModel):
        payload = [item.model_dump() for item in data]
    else:
        payload = data
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def export_text(text: str, path: Path) -> None:
    ensure_parent(path)
    path.write_text(text, encoding="utf-8")
