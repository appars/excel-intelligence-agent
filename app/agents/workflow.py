import json
from dataclasses import asdict
from typing import Any

try:
    from langgraph.graph import END, StateGraph
except ModuleNotFoundError:
    END = "__end__"
    StateGraph = None  # type: ignore[assignment]

from app.agents.llm import LLMClientFactory
from app.agents.state import AgentState
from app.application.analytics_service import AnalyticsService
from app.application.visualization_service import VisualizationService
from app.core.config import Settings
from app.domain.models import AnalysisResult


class ExcelIntelligenceWorkflow:
    def __init__(
        self,
        settings: Settings,
        analytics: AnalyticsService | None = None,
        visualization: VisualizationService | None = None,
    ) -> None:
        self.settings = settings
        self.analytics = analytics or AnalyticsService()
        self.visualization = visualization or VisualizationService()
        self.llm = LLMClientFactory(settings).create()
        self.graph = self._build_graph()

    def _build_graph(self):
        if StateGraph is None:
            return None
        graph = StateGraph(AgentState)
        graph.add_node("planner_agent", self.planner_agent)
        graph.add_node("data_analysis_agent", self.data_analysis_agent)
        graph.add_node("visualization_agent", self.visualization_agent)
        graph.add_node("reporting_agent", self.reporting_agent)
        graph.add_node("reflection_agent", self.reflection_agent)

        graph.set_entry_point("planner_agent")
        graph.add_edge("planner_agent", "data_analysis_agent")
        graph.add_edge("data_analysis_agent", "visualization_agent")
        graph.add_edge("visualization_agent", "reporting_agent")
        graph.add_edge("reporting_agent", "reflection_agent")
        graph.add_edge("reflection_agent", END)
        return graph.compile()

    def run(self, dataset_id: str, objective: str, workbook: dict[str, Any]) -> AnalysisResult:
        initial_state = {
            "dataset_id": dataset_id,
            "objective": objective,
            "workbook": workbook,
            "trace": [],
        }
        if self.graph is None:
            final_state = self.reflection_agent(
                self.reporting_agent(
                    self.visualization_agent(self.data_analysis_agent(self.planner_agent(initial_state)))
                )
            )
        else:
            final_state = self.graph.invoke(initial_state)
        return AnalysisResult(
            dataset_id=dataset_id,
            objective=objective,
            profiles=final_state["profiles"],
            kpis=final_state["kpis"],
            forecasts=final_state["forecasts"],
            anomalies=final_state["anomalies"],
            charts=final_state["charts"],
            executive_summary=final_state["summary"],
            recommendations=final_state["recommendations"],
            agent_trace=final_state["trace"],
        )

    def planner_agent(self, state: AgentState) -> AgentState:
        workbook = state["workbook"]
        plan = [
            "Profile every sheet and identify metric-bearing columns.",
            "Generate KPIs, trend forecasts, and anomaly candidates.",
            "Create dashboard-ready Plotly visualizations.",
            "Produce an executive summary with recommendations.",
            "Reflect on completeness and caveats.",
        ]
        if self.llm:
            prompt = (
                "Create a concise analytics plan for an Excel workbook. "
                f"Objective: {state['objective']}. Sheets: {list(workbook.keys())}."
            )
            response = self.llm.invoke(prompt)
            plan = [line.strip("- ").strip() for line in response.content.splitlines() if line.strip()]
        return {**state, "plan": plan, "trace": [*state.get("trace", []), "Planner Agent created the analysis plan."]}

    def data_analysis_agent(self, state: AgentState) -> AgentState:
        workbook = state["workbook"]
        return {
            **state,
            "profiles": self.analytics.profile_workbook(workbook),
            "kpis": self.analytics.generate_kpis(workbook),
            "forecasts": self.analytics.forecast(workbook),
            "anomalies": self.analytics.detect_anomalies(workbook),
            "trace": [*state.get("trace", []), "Data Analysis Agent profiled sheets, KPIs, forecasts, and anomalies."],
        }

    def visualization_agent(self, state: AgentState) -> AgentState:
        charts = self.visualization.build_charts(state["workbook"])
        return {
            **state,
            "charts": charts,
            "trace": [*state.get("trace", []), "Visualization Agent generated dashboard charts."],
        }

    def reporting_agent(self, state: AgentState) -> AgentState:
        profiles = state["profiles"]
        kpis = state["kpis"]
        anomaly_count = sum(len(items) for items in state["anomalies"].values())
        forecast_count = sum(len(items) for items in state["forecasts"].values())
        summary = (
            f"Analyzed {len(profiles)} sheet(s) for '{state['objective']}'. "
            f"The workbook contains {sum(p.rows for p in profiles):,} rows and "
            f"{sum(p.columns for p in profiles):,} columns. Generated {len(kpis)} KPI(s), "
            f"{forecast_count} forecast point(s), and found {anomaly_count} anomaly candidate(s)."
        )
        recommendations = [
            "Review anomaly candidates before making operational decisions.",
            "Promote the highest-signal KPIs into a recurring executive dashboard.",
            "Add date columns and business calendar metadata to improve forecast quality.",
        ]
        if self.llm:
            payload = {
                "objective": state["objective"],
                "profiles": [asdict(profile) for profile in profiles],
                "kpis": [asdict(kpi) for kpi in kpis],
                "anomaly_count": anomaly_count,
                "forecast_count": forecast_count,
            }
            response = self.llm.invoke(
                "Write an executive analytics summary and 3 recommendations as JSON "
                "with keys summary and recommendations. Data: "
                + json.dumps(payload, default=str)[:12000]
            )
            try:
                parsed = json.loads(response.content)
                summary = parsed.get("summary", summary)
                recommendations = parsed.get("recommendations", recommendations)
            except json.JSONDecodeError:
                summary = response.content
        return {
            **state,
            "summary": summary,
            "recommendations": recommendations,
            "trace": [*state.get("trace", []), "Reporting Agent created the executive narrative."],
        }

    def reflection_agent(self, state: AgentState) -> AgentState:
        caveats = []
        if not state["charts"]:
            caveats.append("No chartable numeric or categorical fields were found.")
        if sum(len(v) for v in state["forecasts"].values()) == 0:
            caveats.append("Forecasting was limited because numeric history was sparse.")
        reflection = "Quality checks passed." if not caveats else " ".join(caveats)
        return {
            **state,
            "reflection": reflection,
            "trace": [*state.get("trace", []), f"Reflection Agent reviewed outputs. {reflection}"],
        }
