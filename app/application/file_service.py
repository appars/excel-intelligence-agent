from pathlib import Path
from uuid import uuid4

import pandas as pd
from fastapi import UploadFile

from app.core.config import Settings


SUPPORTED_EXTENSIONS = {".csv", ".xls", ".xlsx"}


class FileService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def save_upload(self, upload: UploadFile) -> Path:
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            raise ValueError("Only CSV, XLS, and XLSX files are supported.")

        destination = self.settings.upload_dir / f"{uuid4().hex}{suffix}"
        size = 0
        max_bytes = self.settings.max_upload_mb * 1024 * 1024
        with destination.open("wb") as buffer:
            while chunk := await upload.read(1024 * 1024):
                size += len(chunk)
                if size > max_bytes:
                    destination.unlink(missing_ok=True)
                    raise ValueError(f"File exceeds {self.settings.max_upload_mb} MB limit.")
                buffer.write(chunk)
        return destination

    def load_workbook(self, path: str | Path) -> dict[str, pd.DataFrame]:
        path = Path(path)
        suffix = path.suffix.lower()
        if suffix == ".csv":
            return {"Sheet1": pd.read_csv(path)}
        if suffix in {".xlsx", ".xls"}:
            return pd.read_excel(path, sheet_name=None)
        raise ValueError("Unsupported file type.")

    def sheet_names(self, path: str | Path) -> list[str]:
        return list(self.load_workbook(path).keys())
