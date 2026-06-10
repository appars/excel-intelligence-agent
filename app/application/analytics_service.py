from typing import Any

import numpy as np
import pandas as pd

from app.domain.models import KPI, SheetProfile


class AnalyticsService:
    def profile_workbook(self, workbook: dict[str, pd.DataFrame]) -> list[SheetProfile]:
        return [self.profile_sheet(name, frame) for name, frame in workbook.items()]

    def profile_sheet(self, name: str, frame: pd.DataFrame) -> SheetProfile:
        clean = frame.copy()
        numeric = clean.select_dtypes(include=[np.number])
        categorical = clean.select_dtypes(exclude=[np.number])
        numeric_summary = {
            column: {
                "mean": float(series.mean()) if not series.empty else 0.0,
                "median": float(series.median()) if not series.empty else 0.0,
                "min": float(series.min()) if not series.empty else 0.0,
                "max": float(series.max()) if not series.empty else 0.0,
                "std": float(series.std(ddof=0)) if not series.empty else 0.0,
            }
            for column, series in numeric.items()
        }
        categorical_summary = {
            column: {
                "unique": int(series.nunique(dropna=True)),
                "top": None if series.mode(dropna=True).empty else str(series.mode(dropna=True).iloc[0]),
            }
            for column, series in categorical.items()
        }
        return SheetProfile(
            name=name,
            rows=int(clean.shape[0]),
            columns=int(clean.shape[1]),
            column_types={column: str(dtype) for column, dtype in clean.dtypes.items()},
            missing_values={column: int(value) for column, value in clean.isna().sum().items()},
            numeric_summary=numeric_summary,
            categorical_summary=categorical_summary,
        )

    def generate_kpis(self, workbook: dict[str, pd.DataFrame]) -> list[KPI]:
        kpis: list[KPI] = []
        total_rows = sum(len(frame) for frame in workbook.values())
        total_columns = sum(len(frame.columns) for frame in workbook.values())
        kpis.append(KPI("Sheets", str(len(workbook)), rationale="Workbook coverage"))
        kpis.append(KPI("Rows", f"{total_rows:,}", rationale="Total observations"))
        kpis.append(KPI("Columns", f"{total_columns:,}", rationale="Total variables"))

        for sheet, frame in workbook.items():
            numeric = frame.select_dtypes(include=[np.number])
            for column in numeric.columns[:3]:
                series = numeric[column].dropna()
                if series.empty:
                    continue
                kpis.append(
                    KPI(
                        f"{sheet}: avg {column}",
                        f"{series.mean():,.2f}",
                        rationale=f"Mean value for {column}",
                    )
                )
        return kpis[:8]

    def detect_anomalies(self, workbook: dict[str, pd.DataFrame]) -> dict[str, list[dict[str, Any]]]:
        anomalies: dict[str, list[dict[str, Any]]] = {}
        for sheet, frame in workbook.items():
            sheet_anomalies: list[dict[str, Any]] = []
            numeric = frame.select_dtypes(include=[np.number])
            for column in numeric.columns:
                series = numeric[column].dropna()
                if len(series) < 4 or float(series.std(ddof=0)) == 0:
                    continue
                z_scores = (series - series.mean()) / series.std(ddof=0)
                outliers = z_scores[abs(z_scores) >= 2.5]
                for idx, score in outliers.head(10).items():
                    sheet_anomalies.append(
                        {
                            "column": column,
                            "row_index": int(idx) if isinstance(idx, (int, np.integer)) else str(idx),
                            "value": float(series.loc[idx]),
                            "z_score": float(score),
                        }
                    )
            anomalies[sheet] = sheet_anomalies[:20]
        return anomalies

    def forecast(self, workbook: dict[str, pd.DataFrame], periods: int = 6) -> dict[str, list[dict[str, Any]]]:
        forecasts: dict[str, list[dict[str, Any]]] = {}
        for sheet, frame in workbook.items():
            numeric = frame.select_dtypes(include=[np.number])
            if numeric.empty:
                forecasts[sheet] = []
                continue
            column = numeric.columns[0]
            values = numeric[column].dropna().astype(float).to_numpy()
            if len(values) < 3:
                forecasts[sheet] = []
                continue
            x = np.arange(len(values))
            slope, intercept = np.polyfit(x, values, 1)
            future = []
            for offset in range(1, periods + 1):
                next_x = len(values) + offset - 1
                future.append(
                    {
                        "period": offset,
                        "column": column,
                        "forecast": round(float(slope * next_x + intercept), 2),
                    }
                )
            forecasts[sheet] = future
        return forecasts
