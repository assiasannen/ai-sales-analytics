# AI Sales Analytics Platform

## Presentation

AI Sales Analytics Platform is a professional portfolio project scaffold for building a complete analytics platform around a future Kaggle sales dataset. It is designed for data engineering, analytics engineering, BI, machine learning, and AI insight workflows.

The project currently provides a generic, testable architecture. It does not assume business column names and does not include any fake dataset.

## Architecture

```mermaid
flowchart TD
    A[Kaggle CSV / Excel / JSON / Parquet]
    --> B[Python Extraction]

    B --> C[Technical Validation]
    C --> D[(PostgreSQL Raw)]
    D --> E[SQL ELT Transformations]
    E --> F[(Staging)]
    F --> G[(Data Warehouse)]
    G --> H[Power BI]
    G --> I[Machine Learning]
    H --> J[AI Business Context]
    I --> J
    J --> K{AI Provider}
    K --> L[Gemini]
    K --> M[Grok]
    L --> N[Executive Insights]
    M --> N
```

## Stack

Python, pandas, PostgreSQL, SQLAlchemy, Power BI, scikit-learn, FastAPI, Gemini, Grok, Docker, and Pytest.

## ETL vs ELT

ETL extracts data, transforms it in Python, then loads it. ELT extracts data, loads it into the database first, then transforms it with SQL. This project uses a hybrid approach: Python performs extraction and minimal technical validation, PostgreSQL stores raw data, and SQL performs staging and warehouse transformations.

## Installation Windows PowerShell

```powershell
git clone <repository-url>
cd ai-sales-analytics

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements-dev.txt

Copy-Item .env.example .env
```

## Installation Linux/macOS

```bash
git clone <repository-url>
cd ai-sales-analytics

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements-dev.txt

cp .env.example .env
```

## Launch PostgreSQL

```powershell
docker compose up -d
docker compose ps
```

## Test Connection

```powershell
python scripts	est_database_connection.py
```

## Add Dataset

```text
data/raw/nom_dataset.csv
```

## Inspect Dataset

```powershell
python scripts\inspect_dataset.py dataaw
om_dataset.csv
```

## Dry Run

```powershell
python scriptsun_etl.py dataaw
om_dataset.csv --table sales_raw --dry-run
```

## Load Data

```powershell
python scriptsun_etl.py dataaw
om_dataset.csv --table sales_raw
```

## Gemini

Check the available models in your Gemini account, then set:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=your_available_gemini_model
```

If the model is missing, the application raises: `GEMINI_MODEL is required when AI_PROVIDER=gemini.`

## Grok

Check the available models in your xAI account, then set:

```env
AI_PROVIDER=grok
XAI_API_KEY=your_api_key
GROK_MODEL=your_available_grok_model
XAI_BASE_URL=https://api.x.ai/v1
```

If the model is missing, the application raises: `GROK_MODEL is required when AI_PROVIDER=grok.`

## AI Configuration Check Without Live Call

```powershell
python scripts	est_ai_provider.py
```

## Explicit Live AI Test

```powershell
python scripts	est_ai_provider.py --live
```

Without `--live`, no paid provider call is made.

## API

```powershell
uvicorn api.main:app --reload
```

Endpoints:

- `GET /health`
- `GET /api/v1/analytics/summary`
- `POST /api/v1/ai/business-summary`
- `POST /api/v1/ai/dashboard-question`
- `POST /api/v1/ai/recommendations`

## Tests

```powershell
pytest
```

## Quality

```powershell
black .
ruff check .
mypy etl ai api ml
pytest --cov=etl --cov=ai --cov=api
```

## Next Steps

- Choose the Kaggle dataset.
- Read its license.
- Inspect its columns.
- Define data quality rules.
- Create raw tables.
- Create staging transformations.
- Define fact table grain.
- Build the star schema.
- Create Power BI views.
- Build the dashboard.
- Add forecasting and anomaly detection.
- Connect Gemini or Grok insights using aggregate context only.
