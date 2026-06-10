# Excel Intelligence Agent

Production-grade spreadsheet analytics application with a FastAPI backend, Streamlit frontend, LangGraph multi-agent workflow, OpenAI GPT-5 integration, Plotly dashboards, SQLite persistence, PostgreSQL-ready configuration, and PDF/PPTX/Excel exports.

## Architecture

```text
app/
  api/              FastAPI routes and response schemas
  agents/           LangGraph planner, analysis, visualization, reporting, reflection workflow
  application/      Use-case services for files, analytics, visualization
  core/             Settings and environment configuration
  domain/           Business models
  exporters/        PDF, PPTX, Excel export adapters
  infrastructure/   SQLAlchemy database models and repositories
frontend/           Streamlit application
tests/              Unit and API tests
sample_data/        Demo dataset
docs/               API documentation
```

## Agents

1. Planner Agent creates the analysis plan.
2. Data Analysis Agent profiles sheets, generates KPIs, forecasts, and anomaly candidates.
3. Visualization Agent creates Plotly dashboard figures.
4. Reporting Agent writes executive summaries and recommendations.
5. Reflection Agent checks output completeness and caveats.

The workflow runs without an OpenAI key using deterministic analytics. Add `OPENAI_API_KEY` to enable GPT-5 narrative planning and reporting.

## Quick Start

### Prerequisites

- Python 3.12
- Git
- Docker Desktop, optional but recommended for containerized runs
- OpenAI API key, optional. The app still runs deterministic analytics without it.

### Clone From GitHub

Replace the repository URL with your GitHub repository after you create it.

```bash
git clone https://github.com/YOUR_ORG/excel-intelligence-agent.git
cd excel-intelligence-agent
```

## Run Locally On macOS

Install Python 3.12 if needed:

```bash
brew install python@3.12
```

Create the environment and install dependencies:

```bash
cp .env.example .env
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Optional: edit `.env` and set `OPENAI_API_KEY`.

Start the FastAPI backend:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```bash
source .venv/bin/activate
export API_BASE_URL=http://localhost:8000/api/v1
streamlit run frontend/streamlit_app.py
```

Open:

- Frontend: http://localhost:8501
- API docs: http://localhost:8000/docs

## Run Locally On Windows

Install Python 3.12 from https://www.python.org/downloads/windows/ and ensure `py` is available in PowerShell.

Create the environment and install dependencies:

```powershell
Copy-Item .env.example .env
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

Optional: edit `.env` and set `OPENAI_API_KEY`.

Start the FastAPI backend:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

In another PowerShell window:

```powershell
.\.venv\Scripts\Activate.ps1
$env:API_BASE_URL="http://localhost:8000/api/v1"
streamlit run frontend/streamlit_app.py
```

Open:

- Frontend: http://localhost:8501
- API docs: http://localhost:8000/docs

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Open http://localhost:8501.

## PostgreSQL

SQLite is the default. To use PostgreSQL:

```bash
docker compose --profile postgres up --build
```

Set this in `.env`:

```text
DATABASE_URL=postgresql+psycopg://excel_agent:excel_agent@postgres:5432/excel_agent
```

## Tests

macOS:

```bash
source .venv/bin/activate
pytest
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

## Sample Data

Use `sample_data/sales_performance.csv` to exercise uploads, profiling, KPIs, forecasting, anomaly detection, visualizations, executive summaries, and exports.

## Export Formats

The backend can generate:

- PDF executive report
- PPTX board-ready summary deck
- XLSX workbook with KPIs, profiles, forecasts, anomalies, chart inventory, and raw summary JSON

## GitHub Check-In

Initialize and push to a new repository:

```bash
git init
git add .
git commit -m "Initial Excel Intelligence Agent application"
git branch -M main
git remote add origin https://github.com/YOUR_ORG/excel-intelligence-agent.git
git push -u origin main
```

Do not commit `.env`, `.venv/`, `data/`, cache folders, or generated exports. These are already covered by `.gitignore`.
