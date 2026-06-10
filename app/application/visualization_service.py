from typing import Any

import numpy as np
import pandas as pd

try:
    import plotly.express as px
except ModuleNotFoundError:
    px = None


class VisualizationService:
    def build_charts(self, workbook: dict[str, pd.DataFrame]) -> list[dict[str, Any]]:
        charts: list[dict[str, Any]] = []
        if px is None:
            return charts
        for sheet, frame in workbook.items():
            numeric = frame.select_dtypes(include=[np.number])
            if not numeric.empty:
                totals = numeric.sum(numeric_only=True).reset_index()
                totals.columns = ["metric", "value"]
                fig = px.bar(totals.head(10), x="metric", y="value", title=f"{sheet} numeric totals")
                charts.append({"sheet": sheet, "kind": "bar", "title": fig.layout.title.text, "figure": fig.to_json()})

                first_numeric = numeric.columns[0]
                trend = numeric[first_numeric].dropna().reset_index()
                trend.columns = ["index", first_numeric]
                fig = px.line(trend, x="index", y=first_numeric, title=f"{sheet} trend: {first_numeric}")
                charts.append({"sheet": sheet, "kind": "line", "title": fig.layout.title.text, "figure": fig.to_json()})

            categorical = frame.select_dtypes(exclude=[np.number])
            if not categorical.empty:
                column = categorical.columns[0]
                counts = frame[column].astype(str).value_counts().head(8).reset_index()
                counts.columns = [column, "count"]
                fig = px.pie(counts, names=column, values="count", title=f"{sheet} distribution: {column}")
                charts.append({"sheet": sheet, "kind": "pie", "title": fig.layout.title.text, "figure": fig.to_json()})
        return charts[:8]
