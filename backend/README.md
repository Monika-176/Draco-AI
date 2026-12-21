# Team Draco – Backend API (FastAPI + Google Gemini)

## Overview
Provides structured startup idea extraction and multi-agent validation using FastAPI, Pydantic v2, Tavily Search, and the official `google-genai` SDK.

## Setup & Installation
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python 3.12+ virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Set `GEMINI_API_KEY`, `TAVILY_API_KEY`, and optionally `GEMINI_MODEL` (defaults to `gemini-3.5-flash-lite`) and `CORS_ORIGINS`.

## Running the API Server
```bash
uvicorn app.main:app --reload --port 8000
```
API docs are served at `http://localhost:8000/docs`.

## Running Offline Tests
```bash
pip install pytest httpx
pytest tests/
```
Note: `tests/test_gtm_agent.py` and `tests/test_market_opportunity_agent.py` are manual scripts that call live APIs when run directly with `python -m`.