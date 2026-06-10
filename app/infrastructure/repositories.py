import json
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from app.domain.models import UploadedDataset
from app.infrastructure.database import AnalysisRecord, DatasetRecord


class DatasetRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, filename: str, storage_path: str, sheet_names: list[str]) -> UploadedDataset:
        dataset_id = uuid4().hex
        record = DatasetRecord(
            id=dataset_id,
            filename=filename,
            storage_path=storage_path,
            sheet_names=json.dumps(sheet_names),
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return UploadedDataset(
            id=record.id,
            filename=record.filename,
            storage_path=record.storage_path,
            sheet_names=sheet_names,
            created_at=record.created_at or datetime.now(timezone.utc),
        )

    def get(self, dataset_id: str) -> UploadedDataset | None:
        record = self.db.get(DatasetRecord, dataset_id)
        if not record:
            return None
        return UploadedDataset(
            id=record.id,
            filename=record.filename,
            storage_path=record.storage_path,
            sheet_names=json.loads(record.sheet_names or "[]"),
            created_at=record.created_at or datetime.now(timezone.utc),
        )

    def list(self) -> list[UploadedDataset]:
        records = self.db.query(DatasetRecord).order_by(DatasetRecord.created_at.desc()).all()
        return [
            UploadedDataset(
                id=record.id,
                filename=record.filename,
                storage_path=record.storage_path,
                sheet_names=json.loads(record.sheet_names or "[]"),
                created_at=record.created_at or datetime.now(timezone.utc),
            )
            for record in records
        ]


class AnalysisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save(self, dataset_id: str, objective: str, result_json: str) -> str:
        analysis_id = uuid4().hex
        self.db.add(
            AnalysisRecord(
                id=analysis_id,
                dataset_id=dataset_id,
                objective=objective,
                result_json=result_json,
            )
        )
        self.db.commit()
        return analysis_id

    def get(self, analysis_id: str) -> AnalysisRecord | None:
        return self.db.get(AnalysisRecord, analysis_id)
