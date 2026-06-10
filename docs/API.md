# API Documentation

Interactive API documentation is available at `/docs` when the FastAPI service is running.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/v1/health` | Service health check |
| POST | `/api/v1/datasets` | Upload CSV, XLS, or XLSX workbook |
| GET | `/api/v1/datasets` | List uploaded datasets |
| POST | `/api/v1/datasets/{dataset_id}/analyze` | Run the LangGraph agent workflow |
| GET | `/api/v1/analyses/{analysis_id}` | Retrieve a saved analysis |
| POST | `/api/v1/analyses/{analysis_id}/exports/{fmt}` | Create `pdf`, `pptx`, or `xlsx` export |
| GET | `/api/v1/exports/{filename}` | Download generated export |

## Example

```bash
curl -F "file=@sample_data/sales_performance.csv" http://localhost:8000/api/v1/datasets
```

```bash
curl -X POST http://localhost:8000/api/v1/datasets/DATASET_ID/analyze \
  -H "Content-Type: application/json" \
  -d '{"objective":"Find KPIs, risks, forecasts, and executive recommendations."}'
```
