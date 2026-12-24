# TestSense AI

**Multimodal RAG-Based Intelligent Test Failure Analysis Platform**

TestSense AI is an AI-assisted test failure investigation platform designed to analyze Playwright test execution reports, identify failure patterns, retrieve relevant historical failures, and provide actionable debugging recommendations.

The platform aims to combine traditional failure classification with Retrieval-Augmented Generation (RAG) and optional multimodal AI analysis.

## Problem Statement

When automated test suites execute hundreds or thousands of test cases, investigating failures can become time-consuming.

Automation engineers often need to manually examine:

- Playwright execution reports.
- Error messages and stack traces.
- Screenshots and execution traces.
- Application errors and API responses.
- Historical failures and previously identified resolutions.

TestSense AI aims to centralize this investigation process and help engineers identify potential root causes more efficiently.

## Key Features

Planned capabilities:

- Playwright JSON report ingestion and parsing.
- Automated test failure classification.
- Historical failure knowledge base.
- Semantic similarity search using embeddings.
- RAG-based root cause analysis.
- AI-generated debugging recommendations.
- Optional screenshot analysis using vision-capable models.
- Local fallback analysis without an OpenAI API key.
- Interactive dashboard and failure investigation interface.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Test Automation Input | Playwright JSON Reporter |
| AI / LLM | OpenAI API (optional) |
| Embeddings | OpenAI Embeddings (optional) |
| Vector Database | ChromaDB |
| Local Similarity Search | TF-IDF |
| Testing | Pytest, HTTPX |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions, Jenkins |
| Containerization | Docker |

## Architecture Overview

```text
Playwright JSON Reports
          |
          v
     FastAPI Backend
          |
          v
     Report Parser
          |
          v
  Failure Classification
          |
          v
   Document Processing
          |
          v
    Embedding Service
          |
          v
       ChromaDB
          |
          v
    RAG Retrieval
          |
          v
   AI / Local Analyzer
          |
          v
 Root Cause Analysis
          |
          v
   Streamlit Dashboard
```

Optional screenshot analysis will provide additional visual context when a compatible vision model is configured.

## AI and Local Execution Modes

TestSense AI is designed to support two execution modes.

**AI Mode**
- Uses OpenAI embeddings.
- Retrieves similar historical failures.
- Uses a configured LLM to generate evidence-based analysis.
- Supports optional screenshot analysis with a vision-capable model.

**Local Mode**
- Uses deterministic failure classification.
- Supports local similarity matching.
- Provides rule-based root cause suggestions.
- Does not require an OpenAI API key.

AI-generated hypotheses will be distinguished from verified failure evidence.

## Project Structure

```text
TestSense-AI/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   ├── vectorstore/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── components/
│   └── app.py
│
├── sample-reports/
├── data/
├── docs/
├── .github/
│   └── workflows/
├── .env.example
├── .gitignore
└── README.md
```

## Local Setup

### Prerequisites

- Python 3.12
- Git
- Node.js and Playwright (for generating actual test reports in later stages)

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd TestSense-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r backend/requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Add your own OpenAI API key if you want to use AI-powered functionality when that feature is implemented.

### 5. Start the backend

```bash
python -m uvicorn app.main:app --reload --app-dir backend
```

### 6. Access the application

Backend:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

Health Check:

http://127.0.0.1:8000/health

## Development Roadmap

| Day | Planned Work |
|---|---|
| Day 1 | Project initialization and FastAPI setup |
| Day 2 | Playwright report parser and tests |
| Day 3 | Failure classification and document processing |
| Day 4 | Embeddings and ChromaDB integration |
| Day 5 | RAG pipeline, LLM integration and local fallback |
| Day 6 | Streamlit dashboard, Docker and CI/CD |
| Day 7 | End-to-end validation, documentation and release |

## Security and Cost Considerations

- OpenAI integration is optional.
- API credentials must be stored locally and never committed.
- Local fallback functionality should not require paid API access.
- Screenshots and test reports may contain sensitive application data.
- External AI processing should only be enabled when data-sharing policies permit it.

## Project Status

**Current Stage:** Initial backend setup.

This project is being developed incrementally. Features listed above represent planned capabilities and should not be considered implemented until their corresponding development stages are completed.

## License

To be determined.