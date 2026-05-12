# AI Financial Copilot for Investment & Risk Analysis

> Full-stack AI platform that analyzes financial market data, financial statements, and news sentiment to generate investment insights and risk analysis.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0-green)
![FinBERT](https://img.shields.io/badge/FinBERT-NLP-orange)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     React Dashboard (port 3000)                  │
│  Overview │ Stock Detail │ Risk │ Sentiment │ Copilot │ Alerts   │
└────────────────────────────┬─────────────────────────────────────┘
                             │ REST API
┌────────────────────────────┴─────────────────────────────────────┐
│                    FastAPI Backend (port 8000)                    │
│  /api/stocks  /api/risk  /api/sentiment  /api/copilot  /api/alerts│
├──────────────────────────────────────────────────────────────────┤
│  Services Layer                                                  │
│  ┌──────────┐ ┌───────────┐ ┌───────────┐ ┌─────────┐ ┌──────┐ │
│  │ StockSvc │ │  RiskSvc  │ │SentimentSv│ │CopilotSv│ │Alert │ │
│  └────┬─────┘ └─────┬─────┘ └─────┬─────┘ └────┬────┘ └──┬───┘ │
├───────┼─────────────┼─────────────┼────────────┼─────────┼──────┤
│  ML Models    Risk Engine    NLP Pipeline    FAISS       │      │
│  ┌──────────┐ ┌───────────┐ ┌───────────┐ ┌─────────┐   │      │
│  │ XGBoost  │ │ VaR/Sharpe│ │  FinBERT  │ │ Vector  │   │      │
│  │ sklearn  │ │Monte Carlo│ │Transformers│ │  Store  │   │      │
│  └──────────┘ └───────────┘ └───────────┘ └─────────┘   │      │
├──────────────────────────────────────────────────────────┼──────┤
│                    Data Layer                            │      │
│  ┌────────────┐  ┌──────────┐  ┌──────────┐            │      │
│  │ PostgreSQL │  │ yfinance │  │Alpha Vant│            │      │
│  │  (ORM)     │  │   API    │  │  age API │            │      │
│  └────────────┘  └──────────┘  └──────────┘                    │
└──────────────────────────────────────────────────────────────────┘
```

---

## Features

| #   | Feature                         | Description                                                                     |
| --- | ------------------------------- | ------------------------------------------------------------------------------- |
| 1   | **Financial Data Ingestion**    | Dual-source ingestion from Yahoo Finance + Alpha Vantage with auto-fallback     |
| 2   | **Stock Prediction Engine**     | XGBoost + sklearn pipeline with SMA, EMA, RSI, MACD, Bollinger Band features    |
| 3   | **Risk Intelligence Engine**    | Historical/Parametric VaR, Sharpe, Sortino, Beta, Max Drawdown, Monte Carlo GBM |
| 4   | **News Sentiment Analysis**     | FinBERT (ProsusAI/finbert) NLP model on RSS financial headlines                 |
| 5   | **LLM Financial Copilot (RAG)** | FAISS vector store + sentence-transformers for retrieval‑augmented Q&A          |
| 6   | **Dashboard Visualization**     | React + TailwindCSS dark-mode dashboard with Recharts                           |
| 7   | **Alert System**                | Configurable price/risk/sentiment triggers with evaluation engine               |

---

## Project Structure

```
.
├── backend/
│   └── app/
│       ├── main.py              # FastAPI entry point
│       ├── config.py            # Pydantic Settings
│       ├── database.py          # SQLAlchemy async engine
│       ├── api/                 # Route handlers
│       │   ├── stocks.py
│       │   ├── risk.py
│       │   ├── sentiment.py
│       │   ├── copilot.py
│       │   └── alerts.py
│       ├── models/              # ORM models & Pydantic schemas
│       ├── services/            # Business logic layer
│       ├── pipelines/           # Data ingestion & feature engineering
│       └── utils/
├── data_pipeline/               # Standalone ingestion CLI
├── ml_models/                   # XGBoost predictor & trainer
├── news_analysis/               # FinBERT analyzer & news fetcher
├── risk_engine/                 # VaR, portfolio risk, Monte Carlo
├── frontend/
│   └── dashboard/               # React + Vite + TailwindCSS
│       └── src/
│           ├── pages/           # 6 dashboard pages
│           ├── components/      # Sidebar, shared UI
│           └── api.js           # Axios API client
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
├── requirements.txt
└── .env.example
```

---

## Quick Start

### 1. Clone & Configure

```bash
cp .env.example .env
# Edit .env with your ALPHA_VANTAGE_API_KEY and DATABASE_URL
```

### 2. Docker (Recommended)

```bash
docker-compose up --build
```

This starts PostgreSQL (`:5432`), Backend (`:8000`), and Frontend (`:3000`).

### 3. Manual Setup

**Backend:**

```bash
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**

```bash
cd frontend/dashboard
npm install
npm run dev
```

### 4. Data Ingestion

```bash
# Via API
curl -X POST http://localhost:8000/api/stocks/ingest \
  -H "Content-Type: application/json" \
  -d '{"tickers": ["AAPL", "GOOGL", "MSFT"], "period": "1y"}'

# Via CLI
python -m data_pipeline.ingest --tickers AAPL GOOGL MSFT --period 2y
```

### 5. Train ML Models

```bash
python -m ml_models.trainer --tickers AAPL GOOGL MSFT --period 2y --horizon 5
```

---

## API Endpoints

| Method | Endpoint                       | Description                             |
| ------ | ------------------------------ | --------------------------------------- |
| `GET`  | `/api/stocks`                  | List all tracked stocks                 |
| `GET`  | `/api/stocks/{ticker}`         | Stock price history                     |
| `POST` | `/api/stocks/ingest`           | Trigger stock data ingestion            |
| `GET`  | `/api/stocks/{ticker}/predict` | Predict stock prices                    |
| `POST` | `/api/stocks/{ticker}/train`   | Train stock ML model                    |
| `POST` | `/api/stocks/train/all`        | Bulk train all tracked stock models     |
| `GET`  | `/api/crypto`                  | List all tracked crypto assets          |
| `GET`  | `/api/crypto/{ticker}`         | Crypto price history                    |
| `POST` | `/api/crypto/ingest`           | Trigger crypto data ingestion           |
| `GET`  | `/api/crypto/{ticker}/predict` | Predict crypto prices                   |
| `POST` | `/api/crypto/{ticker}/train`   | Train crypto ML model                   |
| `POST` | `/api/crypto/train/all`        | Bulk train all tracked crypto models    |
| `GET`  | `/api/forex`                   | List all tracked forex pairs            |
| `GET`  | `/api/forex/{ticker}`          | Forex price history                     |
| `POST` | `/api/forex/ingest`            | Trigger forex data ingestion            |
| `GET`  | `/api/forex/{ticker}/predict`  | Predict forex prices                    |
| `POST` | `/api/forex/{ticker}/train`    | Train forex ML model                    |
| `POST` | `/api/forex/train/all`         | Bulk train all tracked forex models     |
| `GET`  | `/api/risk/{ticker}`           | Risk metrics (VaR, Sharpe, Monte Carlo) |
| `GET`  | `/api/sentiment/{ticker}`      | FinBERT sentiment analysis              |
| `POST` | `/api/copilot/query`           | RAG copilot Q&A                         |
| `GET`  | `/api/alerts`                  | List alerts                             |
| `POST` | `/api/alerts`                  | Create alert                            |
| `GET`  | `/api/alerts/check`            | Evaluate all active alerts              |
| `GET`  | `/health`                      | Health check                            |

---

## Tech Stack

| Layer      | Technology                                         |
| ---------- | -------------------------------------------------- |
| Backend    | Python 3.11, FastAPI, SQLAlchemy (async), Pydantic |
| ML         | Scikit-learn, XGBoost, joblib                      |
| NLP        | HuggingFace Transformers, FinBERT                  |
| RAG        | FAISS, sentence-transformers                       |
| Data       | Pandas, NumPy, yfinance, Alpha Vantage             |
| Database   | PostgreSQL (asyncpg)                               |
| Frontend   | React 18, Vite, TailwindCSS, Recharts, React Query |
| Deployment | Docker, Docker Compose                             |

---


