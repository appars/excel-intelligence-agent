import pandas as pd

from app.application.analytics_service import AnalyticsService


def test_profile_kpis_forecast_and_anomalies() -> None:
    workbook = {
        "Sales": pd.DataFrame(
            {
                "month": ["Jan", "Feb", "Mar", "Apr", "May"],
                "revenue": [100, 120, 130, 140, 900],
                "cost": [70, 80, 84, 90, 110],
            }
        )
    }
    service = AnalyticsService()

    profiles = service.profile_workbook(workbook)
    kpis = service.generate_kpis(workbook)
    forecasts = service.forecast(workbook, periods=2)
    anomalies = service.detect_anomalies(workbook)

    assert profiles[0].name == "Sales"
    assert profiles[0].rows == 5
    assert any(kpi.label == "Rows" for kpi in kpis)
    assert len(forecasts["Sales"]) == 2
    assert "Sales" in anomalies
