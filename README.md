# 📊 AI-Powered Data Intelligence Platform

> Enterprise platform that puts LLMs directly on top of your Data Warehouse — natural language to SQL, AI-driven insights, automated data quality agents, and intelligent anomaly detection. Built on **Oracle Autonomous Data Warehouse** and **OCI Generative AI**.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](#)
[![Oracle ADW](https://img.shields.io/badge/Oracle_ADW-F80000?style=for-the-badge&logo=oracle&logoColor=white)](#)
[![OCI GenAI](https://img.shields.io/badge/OCI_Generative_AI-F80000?style=for-the-badge&logo=oracle&logoColor=white)](#)
[![dbt](https://img.shields.io/badge/dbt-FF694B?style=for-the-badge&logo=dbt&logoColor=white)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](#)

---

## 📌 Overview

The **AI-Powered Data Intelligence Platform** bridges enterprise **Data Warehousing** and **Generative AI** — enabling business users to query, analyse, and understand their data using natural language, while AI agents continuously monitor data quality and surface anomalies.

Built specifically for the **Oracle ecosystem** (ADW, OCI GenAI, Oracle DB 23ai), this platform makes your DWH an intelligent, conversational asset rather than a passive reporting store.

**Core capabilities:**
- 🗣️ **Text-to-SQL** — natural language → validated Oracle SQL → streamed results
- 💡 **AI Insight Generation** — LLM synthesises query results into business insights
- 🔍 **Data Quality Agents** — autonomous agents detect nulls, duplicates, schema drift, and outliers
- 📈 **Anomaly Detection** — statistical + LLM-based anomaly detection on DWH metrics
- 🏗️ **Medallion Architecture** — Bronze / Silver / Gold data layers with dbt transformations
- 📋 **Automated Reporting** — AI-generated executive summaries from DWH KPIs

---

## 🏗️ Architecture

```
╔══════════════════════════════════════════════════════════════════════════╗
║           AI-POWERED DATA INTELLIGENCE PLATFORM — ARCHITECTURE           ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║   NATURAL LANGUAGE LAYER                                                 ║
║   ┌────────────────────────────────────────────────────────────────┐    ║
║   │  User: "What were our top 5 products by revenue last quarter?"  │    ║
║   └───────────────────────────┬────────────────────────────────────┘    ║
║                               ▼                                          ║
║   TEXT-TO-SQL ENGINE                                                     ║
║   ┌────────────────────────────────────────────────────────────────┐    ║
║   │  1. Schema-aware prompt builder (loads ADW table metadata)      │    ║
║   │  2. OCI GenAI → generates Oracle SQL                           │    ║
║   │  3. SQL validator (safety check — SELECT only, no DML)         │    ║
║   │  4. Query executor → Oracle ADW                                │    ║
║   │  5. LLM insight synthesiser → business narrative               │    ║
║   └───────────────────────────┬────────────────────────────────────┘    ║
║                               ▼                                          ║
║   ORACLE AUTONOMOUS DATA WAREHOUSE (ADW)                                 ║
║   ┌─────────────────────────────────────────────────────────────┐       ║
║   │  GOLD Layer  ── dbt models ── Business KPIs, Aggregates     │       ║
║   │  SILVER Layer ─ dbt models ── Cleaned, validated data       │       ║
║   │  BRONZE Layer ─ Raw ingested data                           │       ║
║   └─────────────────────────────────────────────────────────────┘       ║
║                               ▼                                          ║
║   AI AGENT LAYER (runs on schedule + on-demand)                         ║
║   ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐       ║
║   │ DATA QUALITY │  │  ANOMALY     │  │  INSIGHT REPORTER      │       ║
║   │    AGENT     │  │  DETECTION   │  │                        │       ║
║   │              │  │    AGENT     │  │ Daily KPI summary      │       ║
║   │ Null checks  │  │              │  │ Trend narratives       │       ║
║   │ Duplicates   │  │ Z-score +    │  │ Executive briefings    │       ║
║   │ Schema drift │  │ IQR + LLM    │  │ Slack / email alerts   │       ║
║   │ Referential  │  │ Time-series  │  │                        │       ║
║   └──────────────┘  └──────────────┘  └────────────────────────┘       ║
╚══════════════════════════════════════════════════════════════════════════╝
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **LLM** | OCI Generative AI (Cohere Command R+) · Anthropic Claude · OpenAI GPT-4 |
| **Data Warehouse** | Oracle Autonomous Data Warehouse (ADW) · Oracle DB 23ai |
| **Transformations** | dbt (data build tool) · SQL |
| **Orchestration** | Apache Airflow · OCI Data Integration |
| **Backend** | FastAPI · Python 3.11 · SQLAlchemy |
| **Analytics** | Pandas · NumPy · SciPy (anomaly detection) |
| **Cloud** | OCI (ADW · Object Storage · Data Science · Functions) |
| **Observability** | OpenTelemetry · OCI Logging |

---

## 📁 Project Structure

```
ai-powered-data-intelligence-platform/
│
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # FastAPI endpoints
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Settings & environment config
│   │   ├── llm.py                 # OCI GenAI / Claude / GPT-4 routing
│   │   └── database.py            # Oracle ADW connection management
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── text2sql.py            # Text-to-SQL agent (NL → Oracle SQL)
│   │   ├── insight_agent.py       # AI insight generation from query results
│   │   ├── quality_agent.py       # Data quality monitoring agent
│   │   └── anomaly_agent.py       # Anomaly detection agent
│   │
│   ├── pipelines/
│   │   ├── __init__.py
│   │   ├── medallion.py           # Bronze/Silver/Gold pipeline logic
│   │   └── scheduler.py           # Airflow DAG definitions
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── schema_loader.py       # Load ADW table metadata for prompts
│   │   └── sql_validator.py       # SQL safety validation
│   │
│   └── main.py                    # FastAPI app entrypoint
│
├── dbt/
│   ├── models/
│   │   ├── bronze/                # Raw source models
│   │   ├── silver/                # Cleaned & validated models
│   │   └── gold/                  # Business KPI models
│   ├── dbt_project.yml
│   └── profiles.yml.example
│
├── docs/
│   └── architecture.md
│
├── scripts/
│   ├── setup_adw.sql              # Oracle ADW table setup
│   └── seed_sample_data.py        # Sample data loader
│
├── .github/workflows/ci.yml
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

```bash
git clone https://github.com/GovardhanMahalaxmi/AI-Powered-Data-Intelligence-Platform.git
cd AI-Powered-Data-Intelligence-Platform
cp .env.example .env
# Edit .env with your Oracle ADW credentials and OCI keys
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8002
```

API docs: `http://localhost:8002/docs`

---

## 🔑 Environment Variables

```env
# LLM
LLM_PROVIDER=oci
OCI_COMPARTMENT_ID=ocid1.xxx
OCI_GENAI_ENDPOINT=https://inference.generativeai.us-chicago-1.oci.oraclecloud.com
OCI_MODEL_ID=cohere.command-r-plus
ANTHROPIC_API_KEY=sk-ant-xxx

# Oracle ADW
ORACLE_ADW_DSN=your_adw_name_high
ORACLE_ADW_USER=admin
ORACLE_ADW_PASSWORD=xxx
ORACLE_WALLET_DIR=/opt/oracle/wallet

# dbt
DBT_PROJECT_DIR=./dbt
DBT_TARGET=dev

# App
APP_ENV=development
LOG_LEVEL=INFO
MAX_SQL_ROWS=500
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/query` | Natural language → SQL → streamed results + insights |
| `GET` | `/api/v1/schema` | List available tables and columns |
| `POST` | `/api/v1/quality/run` | Trigger data quality agent on a table |
| `GET` | `/api/v1/quality/report` | Latest data quality report |
| `POST` | `/api/v1/anomaly/detect` | Run anomaly detection on a metric |
| `POST` | `/api/v1/insights/report` | Generate AI executive summary from KPIs |
| `GET` | `/api/v1/health` | Health check |

---

## 🧠 Key Architecture Decisions

| Decision | Choice | Reason |
|---|---|---|
| **DWH** | Oracle Autonomous Data Warehouse | Enterprise standard; auto-scaling, self-tuning, native JSON/vector support |
| **SQL Generation** | Schema-aware prompting | Loading actual table metadata into prompt eliminates hallucinated column names |
| **SQL Safety** | SELECT-only validator | Prevents LLM from generating destructive queries in production DWH |
| **Medallion** | Bronze/Silver/Gold via dbt | Separates raw ingestion from business logic; enables incremental builds |
| **Anomaly Detection** | Statistical (Z-score/IQR) + LLM | Statistical catches numeric outliers; LLM explains them in business context |
| **LLM** | OCI GenAI → Claude fallback | Data residency on OCI; Claude for complex multi-table reasoning |

---

## 🗺️ Roadmap

- [x] Text-to-SQL with Oracle ADW
- [x] AI insight generation
- [x] Data quality monitoring agent
- [x] Statistical anomaly detection
- [x] Medallion architecture (dbt)
- [ ] Real-time streaming anomaly detection (OCI Streaming)
- [ ] Self-healing data quality pipelines
- [ ] Vector embeddings on DWH metadata (Oracle 23ai)
- [ ] Natural language to dbt model generation

---

## 👤 Author

**Govardhan Mahalaxmi** — AI Lead & Architect @ Oracle

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://linkedin.com/in/govardhan-mahalaxmi-248743136)
[![Email](https://img.shields.io/badge/Email-ml.govardhan@gmail.com-EA4335?style=flat&logo=gmail)](mailto:ml.govardhan@gmail.com)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
