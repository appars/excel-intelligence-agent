import json
from dataclasses import asdict

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.agents.workflow import ExcelIntelligenceWorkflow
from app.api.schemas import AnalyzeRequest, AnalyzeResponse, DatasetResponse, ExportResponse, HealthResponse
from app.application.analytics_service import AnalyticsService
from app.application.file_service import FileService
from app.application.visualization_service import VisualizationService
from app.core.config import Settings, get_settings
from app.domain.models import AnalysisResult
from app.domain.models import KPI, SheetProfile
from app.exporters.report_exporter import ReportExporter
from app.infrastructure.database import get_db
from app.infrastructure.repositories import AnalysisRepository, DatasetRepository

router = APIRouter(prefix="/api/v1")


def _dataset_response(dataset) -> DatasetResponse:
    return DatasetResponse(
        id=dataset.id,
        filename=dataset.filename,
        sheet_names=dataset.sheet_names,
        created_at=dataset.created_at.isoformat(),
    )


def _analysis_response(analysis_id: str, result: AnalysisResult) -> AnalyzeResponse:
    return AnalyzeResponse(
        analysis_id=analysis_id,
        dataset_id=result.dataset_id,
        objective=result.objective,
        profiles=[asdict(profile) for profile in result.profiles],
        kpis=[asdict(kpi) for kpi in result.kpis],
        forecasts=result.forecasts,
        anomalies=result.anomalies,
        charts=result.charts,
        executive_summary=result.executive_summary,
        recommendations=result.recommendations,
        agent_trace=result.agent_trace,
    )


def _result_from_json(raw: str) -> AnalysisResult:
    data = json.loads(raw)
    data["profiles"] = [SheetProfile(**profile) for profile in data.get("profiles", [])]
    data["kpis"] = [KPI(**kpi) for kpi in data.get("kpis", [])]
    return AnalysisResult(**data)


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name)


@router.post("/datasets", response_model=DatasetResponse, tags=["Datasets"])
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> DatasetResponse:
    service = FileService(settings)
    repository = DatasetRepository(db)
    try:
        path = await service.save_upload(file)
        sheet_names = service.sheet_names(path)
        dataset = repository.create(file.filename or path.name, str(path), sheet_names)
        return _dataset_response(dataset)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/datasets", response_model=list[DatasetResponse], tags=["Datasets"])
def list_datasets(db: Session = Depends(get_db)) -> list[DatasetResponse]:
    return [_dataset_response(dataset) for dataset in DatasetRepository(db).list()]


@router.post("/datasets/{dataset_id}/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
def analyze_dataset(
    dataset_id: str,
    payload: AnalyzeRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AnalyzeResponse:
    dataset = DatasetRepository(db).get(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    workbook = FileService(settings).load_workbook(dataset.storage_path)
    workflow = ExcelIntelligenceWorkflow(
        settings=settings,
        analytics=AnalyticsService(),
        visualization=VisualizationService(),
    )
    result = workflow.run(dataset_id=dataset.id, objective=payload.objective, workbook=workbook)
    analysis_id = AnalysisRepository(db).save(
        dataset_id=dataset.id,
        objective=payload.objective,
        result_json=json.dumps(asdict(result), default=str),
    )
    return _analysis_response(analysis_id, result)


@router.get("/analyses/{analysis_id}", response_model=AnalyzeResponse, tags=["Analysis"])
def get_analysis(analysis_id: str, db: Session = Depends(get_db)) -> AnalyzeResponse:
    record = AnalysisRepository(db).get(analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return _analysis_response(analysis_id, _result_from_json(record.result_json))


@router.post("/analyses/{analysis_id}/exports/{fmt}", response_model=ExportResponse, tags=["Exports"])
def create_export(
    analysis_id: str,
    fmt: str,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ExportResponse:
    record = AnalysisRepository(db).get(analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    result = _result_from_json(record.result_json)
    try:
        path = ReportExporter(settings.export_dir).export(result, fmt)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ExportResponse(
        analysis_id=analysis_id,
        format=fmt,
        download_url=f"/api/v1/exports/{path.name}",
    )


@router.get("/exports/{filename}", tags=["Exports"])
def download_export(filename: str, settings: Settings = Depends(get_settings)) -> FileResponse:
    path = settings.export_dir / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Export not found.")
    return FileResponse(path, filename=filename)
