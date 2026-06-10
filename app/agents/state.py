from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    dataset_id: str
    objective: str
    workbook: dict[str, Any]
    profiles: list[Any]
    kpis: list[Any]
    forecasts: dict[str, list[dict[str, Any]]]
    anomalies: dict[str, list[dict[str, Any]]]
    charts: list[dict[str, Any]]
    plan: list[str]
    summary: str
    recommendations: list[str]
    reflection: str
    trace: list[str]
