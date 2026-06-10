from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_upload_and_analyze_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "sales.csv"
    csv_path.write_text("region,revenue,cost\nNorth,100,70\nSouth,125,81\nWest,140,90\n", encoding="utf-8")

    with csv_path.open("rb") as handle:
        upload = client.post("/api/v1/datasets", files={"file": ("sales.csv", handle, "text/csv")})
    assert upload.status_code == 200
    dataset_id = upload.json()["id"]

    analysis = client.post(
        f"/api/v1/datasets/{dataset_id}/analyze",
        json={"objective": "Summarize sales performance."},
    )
    assert analysis.status_code == 200
    body = analysis.json()
    assert body["dataset_id"] == dataset_id
    assert body["kpis"]
    assert body["agent_trace"]
