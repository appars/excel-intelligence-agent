from typing import Any

from pydantic import BaseModel, Field


class DatasetResponse(BaseModel):
    id: str
    filename: str
    sheet_names: list[str]
    created_at: str


class AnalyzeRequest(BaseModel):
    objective: str = Field(default="Find executive insights, KPIs, trends, and risks.")


class AnalyzeResponse(BaseModel):
    analysis_id: str
    dataset_id: str
    objective: str
    profiles: list[dict[str, Any]]
    kpis: list[dict[str, Any]]
    forecasts: dict[str, list[dict[str, Any]]]
    anomalies: dict[str, list[dict[str, Any]]]
    charts: list[dict[str, Any]]
    executive_summary: str
    recommendations: list[str]
    agent_trace: list[str]


class ExportResponse(BaseModel):
    analysis_id: str
    format: str
    download_url: str


class HealthResponse(BaseModel):
    status: str
    service: str
