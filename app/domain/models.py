from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class UploadedDataset:
    id: str
    filename: str
    storage_path: str
    created_at: datetime
    sheet_names: list[str] = field(default_factory=list)


@dataclass
class SheetProfile:
    name: str
    rows: int
    columns: int
    column_types: dict[str, str]
    missing_values: dict[str, int]
    numeric_summary: dict[str, dict[str, float]]
    categorical_summary: dict[str, dict[str, Any]]


@dataclass
class KPI:
    label: str
    value: str
    change: str | None = None
    rationale: str | None = None


@dataclass
class AnalysisResult:
    dataset_id: str
    objective: str
    profiles: list[SheetProfile]
    kpis: list[KPI]
    forecasts: dict[str, list[dict[str, Any]]]
    anomalies: dict[str, list[dict[str, Any]]]
    charts: list[dict[str, Any]]
    executive_summary: str
    recommendations: list[str]
    agent_trace: list[str]
