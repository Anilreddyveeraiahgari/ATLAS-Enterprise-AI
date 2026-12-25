# AXIOM AI

## Document Intelligence & Enterprise Knowledge Assistant

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-1C3C3C)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Database-orange)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI-2088FF?logo=githubactions&logoColor=white)

## Overview

**AXIOM AI** is a full-stack, AI-powered document intelligence and enterprise knowledge assistant that enables users to upload documents, perform semantic searches and generate context-aware responses using Retrieval-Augmented Generation (RAG).

The application integrates local Large Language Models (LLMs), LangGraph orchestration, vector search, conversation memory, authentication and persistent storage into a unified knowledge workspace.

It supports both guest and authenticated users, with ownership-based document retrieval, application-level AI guardrails and administrative approval workflows.

---

## 1. Key Features

| Feature | Description |
|---|---|
| AI Knowledge Assistant | Generates context-aware answers using locally hosted language models. |
| Retrieval-Augmented Generation | Retrieves relevant document evidence before generating responses. |
| Document Intelligence | Extracts, processes, chunks and indexes uploaded documents. |
| Semantic Search | Retrieves relevant content using text embeddings and vector similarity. |
| Guest Workspace | Provides temporary document uploads and AI conversations without registration. |
| Private Workspace | Provides authenticated access to private documents and conversations. |
| Conversation Memory | Uses previous messages to understand follow-up questions. |
| Source Citations | Returns supporting document titles, page references and excerpts. |
| AI Guardrails | Applies deterministic input and output safety checks. |
| Human-in-the-Loop | Records administrative approval or rejection of selected requests. |
| User Isolation | Restricts private document retrieval and conversation access by ownership. |
| Administrative Controls | Provides protected metrics, approval and guardrail endpoints. |
| Containerization | Supports consistent local execution using Docker Compose. |
| Continuous Integration | Validates dependencies, Python compilation and Docker builds. |

### Supported Document Formats

| Format | Description |
|---|---|
| PDF | Portable Document Format |
| DOCX | Microsoft Word |
| TXT | Plain text |
| MD | Markdown |

Authenticated document processing limits:

- Maximum file size: 10 MiB.
- Maximum PDF length: 100 pages.
- Chunk size: 1,200 characters.
- Chunk overlap: 180 characters.

---

## 2. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Backend | FastAPI, Uvicorn, Pydantic Settings |
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| LLM Runtime | Ollama |
| Language Model | Qwen3:4B |
| AI Orchestration | LangGraph |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Relational Database | PostgreSQL, Psycopg |
| Document Processing | pypdf, python-docx |
| Authentication | JWT, PyJWT |
| Password Security | pwdlib, Argon2 |
| HTTP Communication | HTTPX, Fetch API |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |
| Testing | Python integration and security tests |

---

## 3. System Architecture

```mermaid
flowchart TD
    U[User Browser] --> UI[AXIOM AI Workspace]
    UI --> API[FastAPI Backend]

    API --> G[Guest API]
    API --> A[Authenticated API]

    G --> GS[Guest Session and Retrieval]
    GS --> LLM[Ollama LLM]

    A --> AUTH[JWT Authentication and Authorization]

    AUTH --> ING[Document Ingestion]
    AUTH --> RAG[LangGraph RAG Workflow]

    ING --> EXT[Text Extraction and Chunking]
    EXT --> EMB[Sentence Transformers]
    EMB --> VDB[(ChromaDB)]

    RAG --> RET[Authorized Semantic Retrieval]
    RET --> VDB
    VDB --> E[Retrieved Evidence]
    E --> LLM

    RAG --> MEM[Conversation Memory]
    MEM --> DB[(PostgreSQL)]

    AUTH --> DB
    API --> ADM[Audit and Approval Services]
    ADM --> DB

    LLM --> GUARD[Output Guardrails]
    GUARD --> RES[Answer and Sources]
    RES --> UI
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Frontend | User interaction, authentication forms, chat, uploads and search. |
| FastAPI | API routing, request validation and application services. |
| LangGraph | Stateful orchestration of authenticated RAG workflows. |
| Sentence Transformers | Converts text into semantic embeddings. |
| ChromaDB | Stores and retrieves document embeddings and metadata. |
| Ollama | Generates responses using a local language model. |
| PostgreSQL | Stores structured account, conversation and operational records. |
| Guardrails | Applies application-level input and output checks. |
| Docker | Packages the application and manages its local runtime. |

---

## 4. RAG Workflow

### Document Ingestion

```mermaid
flowchart LR
    A[Upload] --> B[Validation]
    B --> C[Text Extraction]
    C --> D[Chunking]
    D --> E[Embeddings]
    E --> F[(ChromaDB)]
```

1. Validate the uploaded file.
2. Extract readable document text.
3. Normalize and split text into overlapping chunks.
4. Generate semantic embeddings.
5. Associate document ownership and source metadata.
6. Store embeddings and document chunks in ChromaDB.

### Question Answering

```mermaid
flowchart TD
    A[User Question] --> B[Authentication and Input Guardrails]
    B --> C[Conversation Context]
    C --> D[Semantic Retrieval]
    D --> E[Relevance Filtering]
    E --> F{Relevant Evidence?}
    F -->|Yes| G[Evidence-Based Prompt]
    F -->|No| H[Insufficient Evidence Response]
    G --> I[Ollama LLM]
    I --> J[Output Guardrails]
    J --> K[Answer and Sources]
    H --> K
```

The authenticated RAG workflow uses LangGraph to coordinate conversation context, authorized retrieval, relevance filtering, response generation and output validation.

Previous conversation messages provide context but are not treated as authoritative document evidence.

---

## 5. Project Structure

```text
AXIOM-AI/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   └── app/
│       ├── __init__.py
│       ├── auth.py
│       ├── config.py
│       ├── db.py
│       ├── demo_context.py
│       ├── graph.py
│       ├── guardrails.py
│       ├── guest_routes.py
│       ├── local_embeddings.py
│       ├── local_ingest.py
│       ├── local_routes.py
│       ├── local_vector.py
│       ├── main.py
│       ├── memory.py
│       ├── observability.py
│       ├── ollama_client.py
│       └── rag.py
│
├── frontend/
│   ├── templates/
│   │   ├── dashboard.html
│   │   └── workspace.html
│   └── static/
│       ├── css/
│       │   ├── styles.css
│       │   ├── unified.css
│       │   ├── dashboard.css
│       │   └── workspace.css
│       └── js/
│           └── workspace.js
│
├── tests/
│   ├── test_guest_api.py
│   ├── test_security.py
│   ├── test_authenticated_rag.py
│   └── test_rag_memory.py
│
├── infra/
│   └── migrations/
├── scripts/
├── docs/
├── test/
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── requirements.txt
└── README.md
```

The structure lists the identified application files. Individual auxiliary scripts and migration files are not expanded. Private configuration, generated data, virtual environments and archived source files are excluded.

---

## 6. File Documentation

### Backend — `backend/app/`

| File | Responsibility |
|---|---|
| `__init__.py` | Initializes the Python application package. |
| `main.py` | FastAPI entry point, router registration, frontend serving, health checks, chat, feedback, administrative metrics and approval endpoints. |
| `auth.py` | Account registration, login, password verification, JWT processing and authenticated identity resolution. |
| `config.py` | Centralized environment variables, database configuration, LLM settings, retrieval thresholds and application settings. |
| `db.py` | PostgreSQL connectivity and supporting database operations. |
| `demo_context.py` | Defines application principal and identity context used by authorization-aware workflows. |
| `graph.py` | Implements the LangGraph RAG workflow, state management, evidence retrieval, generation and output validation. |
| `guardrails.py` | Implements deterministic input and output safety checks. |
| `guest_routes.py` | Handles guest sessions, temporary uploads, document search, conversations and workspace reset. |
| `local_embeddings.py` | Generates semantic text embeddings using Sentence Transformers. |
| `local_ingest.py` | Validates uploads, extracts document text, creates chunks, prepares metadata, stores files and coordinates indexing. |
| `local_routes.py` | Provides authenticated document upload and semantic search endpoints. |
| `local_vector.py` | Manages ChromaDB collections, vector indexing, similarity search, ownership filtering and deletion. |
| `memory.py` | Provides conversation history and memory-related functionality. |
| `observability.py` | Provides application tracing and observability utilities. |
| `ollama_client.py` | Constructs prompts, communicates with Ollama and retrieves generated responses. |
| `rag.py` | Exposes the graph-based RAG workflow to application services. |

### Frontend — `frontend/`

| File | Responsibility |
|---|---|
| `templates/workspace.html` | Primary application interface containing chat, authentication, document upload, search and navigation. |
| `templates/dashboard.html` | Dashboard-related template retained in the repository. |
| `static/js/workspace.js` | Handles API requests, authentication, guest and private modes, uploads, search, chat and dynamic interface updates. |
| `static/css/workspace.css` | Primary workspace styling. |
| `static/css/styles.css` | General application styling. |
| `static/css/unified.css` | Shared interface styling. |
| `static/css/dashboard.css` | Dashboard-related styling. |

### Testing — `tests/`

| File | Responsibility |
|---|---|
| `test_guest_api.py` | Validates guest sessions, uploads, search and workspace operations. |
| `test_security.py` | Validates authentication, user isolation, private document access, conversation ownership and administrative restrictions. |
| `test_authenticated_rag.py` | Tests authenticated document retrieval and RAG responses. |
| `test_rag_memory.py` | Tests conversation memory and follow-up questions. |

### Infrastructure and Configuration

| File or Directory | Responsibility |
|---|---|
| `Dockerfile` | Defines the Python container, dependencies, non-root runtime user and application startup. |
| `compose.yaml` | Configures the API service, environment, port mapping and persistent storage. |
| `requirements.txt` | Defines Python dependencies and version constraints. |
| `.env.example` | Provides example runtime configuration without private credentials. |
| `.gitignore` | Excludes sensitive, generated and local development files from Git. |
| `.dockerignore` | Excludes unnecessary and sensitive files from Docker builds. |
| `.github/workflows/ci.yml` | Defines the continuous integration workflow. |
| `infra/migrations/` | Contains PostgreSQL schema migration resources. |
| `scripts/` | Contains supporting development and operational scripts. |
| `docs/` | Contains supplementary documentation. |
| `test/` | Contains additional testing resources. |
| `README.md` | Provides project documentation. |

---

## 7. Database and Storage

### PostgreSQL

Stores structured application records, including:

- User accounts.
- Conversations and messages.
- Approval requests.
- Audit events.
- Feedback records.

### ChromaDB

Stores semantic document information, including:

- Document chunks and embeddings.
- Document identifiers.
- Tenant and owner identifiers.
- Document titles.
- Page references.
- Chunk indexes.

### Persistent File Storage

```text
/srv/data/
├── uploads/
├── chroma/
└── huggingface/
```

| Directory | Purpose |
|---|---|
| `uploads/` | Uploaded document files. |
| `chroma/` | Persistent vector database. |
| `huggingface/` | Embedding model cache. |

Authenticated vector indexing and relational document catalog records are separate operations. Indexed uploads are not necessarily registered in the relational document catalog.

---

## 8. API Reference

Interactive API documentation:

http://127.0.0.1:8001/api/docs

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register an account. |
| POST | `/api/auth/login` | Authenticate a user. |
| GET | `/api/auth/me` | Retrieve authenticated identity. |

### Guest Workspace

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/guest/session` | Initialize or retrieve a guest session. |
| GET | `/api/guest/documents` | Retrieve guest documents. |
| POST | `/api/guest/upload` | Upload a temporary document. |
| GET | `/api/guest/search` | Search guest knowledge. |
| POST | `/api/guest/chat` | Submit a guest question. |
| POST | `/api/guest/new-chat` | Start a new conversation. |
| POST | `/api/guest/reset` | Reset the guest workspace. |

### Authenticated Workspace

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/local/upload` | Upload a private document. |
| GET | `/api/local/search` | Search authorized documents. |
| GET | `/api/documents` | Retrieve authorized relational document records. |
| POST | `/api/chat` | Submit an authenticated question. |
| GET | `/api/conversations/{conversation_id}/messages` | Retrieve conversation messages. |
| POST | `/api/feedback` | Submit feedback. |

### Administration

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/admin/metrics` | Retrieve administrative metrics. |
| GET | `/api/admin/guardrails` | Retrieve guardrail event summaries. |
| GET | `/api/approvals` | Retrieve authorized approval requests. |
| POST | `/api/approvals/{approval_id}/decision` | Record an approval or rejection. |

### Health Checks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health/live` | Verify application liveness. |
| GET | `/health/ready` | Verify database readiness. |

---

## 9. Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Docker Desktop
- Ollama
- PostgreSQL

### Step 1 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AXIOM-AI.git
cd AXIOM-AI
```

Replace `YOUR_USERNAME` with the repository owner's GitHub username.

### Step 2 — Create a Virtual Environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The host virtual environment is used for development and integration tests. Docker installs its own runtime dependencies.

### Step 3 — Configure Environment Variables

For a fresh installation:

```bash
cp .env.example .env
```

Configure the following environment variables:

```env
APP_ENV=development

DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE

JWT_SECRET=YOUR_SECURE_RANDOM_SECRET
JWT_ISSUER=axiom-ai
JWT_AUDIENCE=axiom-ai-users
JWT_EXPIRE_MINUTES=60

LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_CHAT_MODEL=qwen3:4b

VECTOR_PROVIDER=chroma
MIN_RELEVANCE=0.35

AXIOM_DATA_DIR=./data
HF_HOME=./data/huggingface

RIUS_DISABLED=true
RIUS_CAPTURE_CONTENT=false
```

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Preserve compatible JWT settings when using an existing installation. Never commit the actual `.env` file.

### Step 4 — Configure PostgreSQL

Create a PostgreSQL database and configure `DATABASE_URL`.

Apply the appropriate schema migrations from:

```text
infra/migrations/
```

Ensure the database hostname is reachable from the Docker container. The database must be initialized before authenticated operations can run.

### Step 5 — Configure Ollama

Start the Ollama service and download the configured model:

```bash
ollama pull qwen3:4b
ollama list
```

Verify Ollama connectivity:

```bash
curl http://127.0.0.1:11434/api/tags
```

Docker Desktop accesses the host Ollama service through:

```text
http://host.docker.internal:11434
```

### Step 6 — Configure Persistent Storage

The existing Compose configuration uses an external volume. Create it only if it does not already exist:

```bash
docker volume inspect atlas-enterprise-ai_chroma_data \
  >/dev/null 2>&1 || \
docker volume create atlas-enterprise-ai_chroma_data
```

The original internal volume name is preserved to maintain existing application data.

### Step 7 — Build and Run

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

### Step 8 — Verify Application Health

```bash
curl --retry 5 --retry-all-errors --retry-delay 2 \
-fsS http://127.0.0.1:8001/health/live

curl -fsS http://127.0.0.1:8001/health/ready
```

Expected responses:

```json
{"status":"alive"}
```

```json
{"status":"ready"}
```

The readiness endpoint verifies database connectivity, not every AI dependency.

### Application URLs

| Service | URL |
|---|---|
| Web Application | http://127.0.0.1:8001 |
| API Documentation | http://127.0.0.1:8001/api/docs |
| Liveness | http://127.0.0.1:8001/health/live |
| Readiness | http://127.0.0.1:8001/health/ready |

### Docker Management

```bash
# View application logs
docker compose logs -f api

# Restart the application
docker compose restart api

# Rebuild the application
docker compose up -d --build

# Stop and remove containers
docker compose down
```

Do not delete persistent volumes containing application data.

---

## 10. Testing and Validation

Start the application before running integration tests.

```bash
export PYTHONPATH="$PWD/backend"

python -m pip check
python -m compileall -q backend tests

python -m tests.test_guest_api
python -m tests.test_security
python -m tests.test_authenticated_rag
python -m tests.test_rag_memory
```

Test clients must target port `8001` when using the current Docker Compose configuration.

### Verified Test Results

| Validation | Status |
|---|---|
| Python compilation | Passed |
| Docker image build | Passed |
| Container startup | Passed |
| Application liveness | Passed |
| Database readiness | Passed |
| Guest API tests | Passed |
| Authentication and security tests | Passed |
| Private document upload and retrieval | Passed |
| Cross-user document isolation | Passed |
| Authenticated chat | Passed |
| Conversation ownership | Passed |
| Administrative access restrictions | Passed |
| Anonymous access restrictions | Passed |
| Dedicated authenticated RAG tests | Pending successful rerun |
| Dedicated conversation memory tests | Pending verification |

Integration tests should use dedicated development accounts and databases because they create application records and documents.

---

## 11. Security

AXIOM AI implements the following application-level security controls:

| Control | Implementation |
|---|---|
| Authentication | JWT-based authenticated API access. |
| Password Protection | Password hashing and verification with Argon2 support. |
| Authorization | Principal and resource ownership validation. |
| Document Isolation | Tenant and owner-based vector retrieval filtering. |
| Conversation Isolation | Ownership checks for conversation history and follow-up requests. |
| File Validation | Supported extensions, upload limits and parsing validation. |
| Input Guardrails | Deterministic checks before selected AI operations. |
| Output Guardrails | Checks generated responses for selected unsafe or sensitive patterns. |
| Administrative Access | Protected administrative endpoints. |
| Human-in-the-Loop | Administrative approval decisions and audit records. |
| Secret Management | Environment-based configuration. |
| Container Security | Non-root runtime user and local loopback port binding. |

Retrieved document content is treated as untrusted evidence rather than executable instructions.

Approval decisions are recorded without automatically executing the requested action.

Local security tests do not constitute a complete production security audit. Dependency vulnerability findings and secret-scanning results require review before public distribution.

---

## 12. Continuous Integration

The GitHub Actions workflow is located at:

```text
.github/workflows/ci.yml
```

The configured CI pipeline performs:

1. Source code checkout.
2. Python environment setup.
3. Dependency installation.
4. Dependency consistency checks.
5. Python compilation.
6. Docker image build.

The workflow validates application changes without requiring a cloud deployment environment.

Runtime integration tests require a running application, PostgreSQL and Ollama. They are not automatically validated by the configured build-only CI workflow.

---

## 13. Limitations

- RAG reduces but does not eliminate language-model hallucinations.
- Scanned PDFs without extractable text require OCR, which is not currently implemented.
- Local inference performance depends on available hardware.
- Guest workspace data is temporary.
- Approval workflows record decisions without executing external actions.
- Not every administrative endpoint has a dedicated frontend interface.
- Production security and deployment readiness have not been fully established.

---

## 14. Credits and License

AXIOM AI is an adapted and reorganized implementation based on:

[ATLAS Enterprise AI](https://github.com/entbappy/ATLAS-Enterprise-AI)

The implementation includes local AI integration, unified workspace development, application reorganization, security controls and containerized execution.

Original authorship and applicable upstream licensing requirements must be preserved. Verify the upstream license before public distribution.

---

**AXIOM AI — Document Intelligence & Enterprise Knowledge Assistant**

*Retrieval-Augmented Generation · Local LLMs · Semantic Search · AI Workflow Orchestration*