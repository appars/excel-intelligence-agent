import json
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from app.domain.models import AnalysisResult


class ReportExporter:
    def __init__(self, export_dir: Path) -> None:
        self.export_dir = export_dir
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export(self, result: AnalysisResult, fmt: str) -> Path:
        fmt = fmt.lower()
        if fmt == "pdf":
            return self.to_pdf(result)
        if fmt == "pptx":
            return self.to_pptx(result)
        if fmt in {"xlsx", "excel"}:
            return self.to_excel(result)
        raise ValueError("Supported export formats are pdf, pptx, and xlsx.")

    def to_pdf(self, result: AnalysisResult) -> Path:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        path = self.export_dir / f"analysis_{result.dataset_id}.pdf"
        doc = canvas.Canvas(str(path), pagesize=letter)
        width, height = letter
        y = height - 54
        doc.setFont("Helvetica-Bold", 16)
        doc.drawString(54, y, "Excel Intelligence Agent Report")
        y -= 32
        doc.setFont("Helvetica", 10)
        for line in self._wrap(result.executive_summary, 95):
            doc.drawString(54, y, line)
            y -= 14
        y -= 12
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(54, y, "KPIs")
        y -= 18
        doc.setFont("Helvetica", 10)
        for kpi in result.kpis:
            doc.drawString(54, y, f"- {kpi.label}: {kpi.value}")
            y -= 14
            if y < 72:
                doc.showPage()
                y = height - 54
        y -= 12
        doc.setFont("Helvetica-Bold", 12)
        doc.drawString(54, y, "Recommendations")
        y -= 18
        doc.setFont("Helvetica", 10)
        for rec in result.recommendations:
            for line in self._wrap(f"- {rec}", 95):
                doc.drawString(54, y, line)
                y -= 14
        doc.save()
        return path

    def to_pptx(self, result: AnalysisResult) -> Path:
        from pptx import Presentation

        path = self.export_dir / f"analysis_{result.dataset_id}.pptx"
        deck = Presentation()
        title_slide = deck.slides.add_slide(deck.slide_layouts[0])
        title_slide.shapes.title.text = "Excel Intelligence Agent"
        title_slide.placeholders[1].text = result.objective

        summary_slide = deck.slides.add_slide(deck.slide_layouts[1])
        summary_slide.shapes.title.text = "Executive Summary"
        summary_slide.placeholders[1].text = result.executive_summary

        kpi_slide = deck.slides.add_slide(deck.slide_layouts[1])
        kpi_slide.shapes.title.text = "Key KPIs"
        kpi_slide.placeholders[1].text = "\n".join(f"{k.label}: {k.value}" for k in result.kpis)

        rec_slide = deck.slides.add_slide(deck.slide_layouts[1])
        rec_slide.shapes.title.text = "Recommendations"
        rec_slide.placeholders[1].text = "\n".join(result.recommendations)
        deck.save(path)
        return path

    def to_excel(self, result: AnalysisResult) -> Path:
        path = self.export_dir / f"analysis_{result.dataset_id}.xlsx"
        with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
            pd.DataFrame([asdict(kpi) for kpi in result.kpis]).to_excel(writer, sheet_name="KPIs", index=False)
            pd.DataFrame([asdict(profile) for profile in result.profiles]).to_excel(
                writer, sheet_name="Profiles", index=False
            )
            pd.DataFrame(result.recommendations, columns=["recommendation"]).to_excel(
                writer, sheet_name="Recommendations", index=False
            )
            pd.DataFrame(
                [{"sheet": sheet, **item} for sheet, items in result.anomalies.items() for item in items]
            ).to_excel(writer, sheet_name="Anomalies", index=False)
            pd.DataFrame(
                [{"sheet": sheet, **item} for sheet, items in result.forecasts.items() for item in items]
            ).to_excel(writer, sheet_name="Forecasts", index=False)
            pd.DataFrame(
                [{"title": chart["title"], "kind": chart["kind"], "sheet": chart["sheet"]} for chart in result.charts]
            ).to_excel(writer, sheet_name="Charts", index=False)
            pd.DataFrame(
                [{"executive_summary": result.executive_summary, "raw_json": json.dumps(asdict(result), default=str)}]
            ).to_excel(writer, sheet_name="Summary", index=False)
        return path

    @staticmethod
    def _wrap(text: str, width: int) -> list[str]:
        words = text.split()
        lines: list[str] = []
        line = ""
        for word in words:
            if len(line) + len(word) + 1 > width:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        if line:
            lines.append(line)
        return lines
