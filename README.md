
# AXIOM Enterprise AI

### Enterprise Document Intelligence & Knowledge Assistant

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-1C3C3C)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black)
![Groq](https://img.shields.io/badge/Groq-Cloud_Inference-orange)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Database-orange)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI-2088FF?logo=githubactions&logoColor=white)

## Live Demo

**Application:** [AXIOM AI Live Demo](https://axiom-ai-demo.streamlit.app/)

**Repository:** [AXIOM-Enterprise-AI](https://github.com/Anilreddyveeraiahgari/AXIOM-Enterprise-AI)

The public demonstration supports document ingestion, semantic
retrieval, AI-generated answers, supporting sources and
session-based conversations without requiring registration.

---

## Overview

AXIOM AI is a full-stack enterprise document intelligence
and knowledge assistant powered by Retrieval-Augmented
Generation (RAG).

The application enables users to upload documents, perform
semantic searches, retrieve relevant evidence and generate
context-aware responses from organizational knowledge.

It integrates Large Language Models (LLMs), LangGraph
orchestration, vector search, persistent conversation
memory, authentication, application-level guardrails,
human-in-the-loop approvals and observability utilities.

The project provides a complete local application using
FastAPI and Docker Compose, alongside a lightweight public
demonstration deployed on Streamlit Community Cloud.

---

## 1. Key Features

| Feature | Description |
|---|---|
| Document Intelligence | Extracts, processes, chunks and indexes uploaded documents. |
| Retrieval-Augmented Generation | Retrieves relevant evidence before generating answers. |
| Semantic Search | Uses text embeddings and vector similarity for document retrieval. |
| Multi-Provider LLM Integration | Supports Ollama and Groq through a unified provider interface. |
| LangGraph Orchestration | Coordinates retrieval, generation and output validation. |
| Guest Workspace | Supports temporary document uploads and conversations without registration. |
| Private Workspace | Provides authenticated access to private documents and conversations. |
| Conversation Memory | Maintains conversational context for follow-up questions. |
| Source Citations | Returns supporting document titles, page references and excerpts. |
| Conflict Handling | Instructs local models to acknowledge conflicting evidence instead of assuming authority. |
| JWT Authentication | Secures authenticated application endpoints. |
| User Isolation | Restricts document retrieval and conversation access by ownership. |
| AI Guardrails | Applies deterministic input and output validation. |
| Human-in-the-Loop | Records administrative approval and rejection decisions. |
| Observability | Provides tracing utilities, audit records and administrative metrics. |
| Persistent Storage | Uses PostgreSQL and ChromaDB for structured and vector data. |
| Containerization | Provides consistent local execution through Docker Compose. |
| Continuous Integration | Validates dependencies, Python compilation and Docker builds. |
| Public Deployment | Provides an interactive Streamlit-based portfolio demonstration. |

### Supported Document Formats

| Format | Description |
|---|---|
| PDF | Portable Document Format |
| DOCX | Microsoft Word |
| TXT | Plain text |
| MD | Markdown |

Authenticated document processing configuration:

- Maximum upload size: 10 MiB
- Maximum PDF length: 100 pages
- Chunk size: 1,200 characters
- Chunk overlap: 180 characters

The public demo additionally applies document, chunk
and request limits.

---

## 2. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Backend | FastAPI, Uvicorn, Pydantic Settings |
| Local Frontend | HTML, CSS, JavaScript, Jinja2 |
| Public Frontend | Streamlit |
| Local LLM Runtime | Ollama |
| Local Language Model | Qwen3:4B |
| Cloud Inference | Groq |
| Public Language Model | OpenAI GPT-OSS 120B |
| AI Orchestration | LangGraph |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Relational Database | PostgreSQL 16 |
| Database Driver | Psycopg |
| Document Processing | pypdf, python-docx |
| Authentication | JWT, PyJWT |
| Password Security | pwdlib, Argon2 |
| HTTP Communication | HTTPX, Fetch API |
| Observability | Application tracing and RIUS utilities |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |
| Public Hosting | Streamlit Community Cloud |
| Testing | Python integration and security tests |

---

## 3. System Architecture

```mermaid
flowchart TD
    U[User Browser]

    subgraph LOCAL[Local AXIOM Application]
        UI[HTML CSS JavaScript Workspace]
        API[FastAPI Backend]
        G[Guest API]
        A[Authenticated API]
        AUTH[JWT Authentication]

        ING[Document Ingestion]
        EXT[Text Extraction and Chunking]
        EMB[Sentence Transformers]
        VDB[(ChromaDB)]

        RAG[LangGraph Workflow]
        IN[Input Guardrails]
        RET[Authorized Retrieval]
        GEN[LLM Provider Interface]
        OLL[Ollama Qwen3 4B]
        GROQ[Optional Groq Inference]
        OUT[Output Guardrails]
        MEM[Conversation Memory]
        DB[(PostgreSQL 16)]
        ADM[Audit and Approval Services]

        UI --> API
        API --> G
        G --> GS[Guest Session and Keyword Retrieval]
        GS --> OLL

        API --> A
        A --> AUTH
        AUTH --> ING
        AUTH --> IN

        ING --> EXT
        EXT --> EMB
        EMB --> VDB

        IN --> RAG
        RAG --> RET
        RET --> VDB
        VDB --> GEN

        GEN --> OLL
        GEN --> GROQ

        OLL --> OUT
        GROQ --> OUT
        OUT --> UI

        RAG --> MEM
        MEM --> DB
        AUTH --> DB
        API --> ADM
        ADM --> DB
    end

    subgraph PUBLIC[Streamlit Community Cloud]
        ST[Streamlit Workspace]
        SI[Document Processing]
        SE[Sentence Transformers]
        SV[(Demo ChromaDB)]
        SG[LangGraph RAG Workflow]
        SL[Groq GPT OSS 120B]
        SM[Session Conversation Memory]

        ST --> SI
        SI --> SE
        SE --> SV
        ST --> SG
        SG --> SV
        SG --> SL
        SG --> SM
        SL --> ST
    end

    U --> UI
    U --> ST
```

The local application and public demonstration share
the underlying document intelligence approach but use
different deployment and storage configurations.

The public demo does not depend on the locally hosted
PostgreSQL database or Ollama server.

---

## 4. RAG Workflow

### Document Ingestion

```mermaid
flowchart LR
    A[Document Upload]
    B[File Validation]
    C[Text Extraction]
    D[Text Chunking]
    E[Embedding Generation]
    F[Metadata Assignment]
    G[(ChromaDB)]

    A --> B --> C --> D --> E --> F --> G
```

1. Validate the uploaded file and supported format.
2. Extract readable document text.
3. Normalize and divide text into overlapping chunks.
4. Generate semantic embeddings.
5. Associate document identifiers, ownership and source metadata.
6. Store embeddings and document chunks in ChromaDB.

### Question Answering

```mermaid
flowchart TD
    A[User Question]
    B[Input Guardrails]
    C[Conversation Context]
    D[Authorized Semantic Retrieval]
    E[Relevance Filtering]
    F{Relevant Evidence}
    G[Evidence Based Prompt]
    H[Insufficient Evidence Response]
    I[Ollama or Groq]
    J[Output Guardrails]
    K[Answer and Sources]

    A --> B --> C --> D --> E --> F
    F -->|Yes| G --> I --> J --> K
    F -->|No| H --> K
```

Conversation history provides context for follow-up
questions but is not treated as authoritative evidence.

Retrieved documents are treated as untrusted data rather
than executable instructions.

The local guest workspace uses a separate lightweight
keyword-retrieval path over sample and uploaded documents.

---

## 5. Application and Deployment Modes

| Feature | Local Application | Public Demonstration |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Streamlit |
| Backend | FastAPI | Streamlit application with shared RAG modules |
| Language Model | Ollama | Groq |
| Retrieval | ChromaDB for private RAG | ChromaDB |
| Authentication | JWT | Guest session |
| Conversation Memory | PostgreSQL for authenticated users | Session-based |
| Persistent User Accounts | Supported | Not available |
| Administrative Controls | Protected endpoints | Not available |
| HITL Approvals | Supported | Not available |
| Hosting | Docker Compose | Streamlit Community Cloud |

Both interfaces use consistent AXIOM branding and a
charcoal-and-amber visual theme.

---

## 6. Project Structure

```text
AXIOM-Enterprise-AI/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── .streamlit/
│   └── config.toml
│
├── backend/
│   └── app/
│       ├── __init__.py
│       ├── auth.py
│       ├── config.py
│       ├── db.py
│       ├── demo_context.py
│       ├── graph.py
│       ├── groq_client.py
│       ├── guardrails.py
│       ├── guest_routes.py
│       ├── llm_client.py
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
├── infra/
│   └── migrations/
│       ├── 001_users.sql
│       ├── 002_conversations.sql
│       └── 003_application_tables.sql
│
├── tests/
│   ├── test_guest_api.py
│   ├── test_security.py
│   ├── test_authenticated_rag.py
│   └── test_rag_memory.py
│
├── docs/
├── scripts/
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── requirements.txt
└── README.md
```

The tree lists the principal application files.

The public deployment also includes a `streamlit_app.py`
entry point in its configured application directory.

Generated data, caches, virtual environments and private
configuration are excluded from the documented structure.

---

## 7. File Documentation

### Backend — `backend/app/`

| File | Responsibility |
|---|---|
| `__init__.py` | Initializes the application package. |
| `main.py` | FastAPI entry point, router registration, frontend serving, health checks, authenticated chat and administrative endpoints. |
| `auth.py` | User registration, login, password verification, JWT generation and identity resolution. |
| `config.py` | Application settings and environment-based configuration. |
| `db.py` | PostgreSQL connections, transactions and audit operations. |
| `demo_context.py` | Application principal and identity context used by authorization-aware workflows. |
| `graph.py` | LangGraph state management, retrieval, generation and output validation. |
| `llm_client.py` | Selects the configured LLM provider. |
| `ollama_client.py` | Generates locally hosted, document-grounded LLM responses. |
| `groq_client.py` | Integrates Groq API inference. |
| `guardrails.py` | Implements deterministic input and output safety checks. |
| `guest_routes.py` | Handles guest sessions, temporary documents, retrieval, chat and workspace reset. |
| `local_embeddings.py` | Generates semantic embeddings using Sentence Transformers. |
| `local_ingest.py` | Validates files, extracts text, creates chunks and coordinates vector indexing. |
| `local_routes.py` | Provides authenticated document upload and semantic search endpoints. |
| `local_vector.py` | Manages ChromaDB collections, vector insertion, retrieval, ownership filtering and deletion. |
| `memory.py` | Stores and retrieves conversation history with ownership validation. |
| `observability.py` | Provides application tracing and observability utilities. |
| `rag.py` | Exposes the graph-based RAG workflow to application services. |

### Frontend — `frontend/`

| File | Responsibility |
|---|---|
| `templates/workspace.html` | Primary interface for knowledge chat, authentication, documents and workspace navigation. |
| `templates/dashboard.html` | Dashboard-related template retained in the project. |
| `static/js/workspace.js` | Handles API requests, authentication, chat, uploads and dynamic interface updates. |
| `static/css/workspace.css` | Primary AXIOM workspace styling. |
| `static/css/styles.css` | General application styling. |
| `static/css/unified.css` | Shared interface styles. |
| `static/css/dashboard.css` | Dashboard-related styles. |

### Public Demonstration

| File | Responsibility |
|---|---|
| `streamlit_app.py` | Public workspace, document ingestion, session isolation, Groq inference, chat and supporting sources. |
| `.streamlit/config.toml` | Streamlit theme and application appearance. |

### Database Migrations

| File | Responsibility |
|---|---|
| `001_users.sql` | Creates the user account table. |
| `002_conversations.sql` | Creates conversations and ownership indexes. |
| `003_application_tables.sql` | Creates chat messages, documents, approvals, feedback and audit events. |

### Infrastructure

| File or Directory | Responsibility |
|---|---|
| `Dockerfile` | Defines the Python application container. |
| `compose.yaml` | Configures FastAPI, PostgreSQL, networking and persistent volumes. |
| `requirements.txt` | Defines Python dependencies. |
| `.env.example` | Provides example configuration with credential placeholders. |
| `.gitignore` | Excludes sensitive and generated files. |
| `.dockerignore` | Excludes unnecessary files from Docker build context. |
| `.github/workflows/ci.yml` | Defines continuous integration checks. |
| `scripts/` | Supporting development and operational scripts. |
| `docs/` | Project documentation and architecture resources. |

---

## 8. Database and Storage

### PostgreSQL

PostgreSQL runs locally using Docker Compose.

| Table | Purpose |
|---|---|
| `users` | User accounts and authentication records. |
| `conversations` | Conversation ownership and metadata. |
| `chat_messages` | Persistent user and assistant messages. |
| `documents` | Relational document catalog records. |
| `approvals` | Human-in-the-loop approval requests and decisions. |
| `feedback` | User feedback records. |
| `audit_events` | Application and security-related audit events. |

### ChromaDB

ChromaDB stores:

- Document chunks
- Semantic embeddings
- Document identifiers
- Tenant and owner identifiers
- Document titles
- Page references
- Chunk indexes

Vector indexing and relational document catalog records
are separate operations.

### Persistent Docker Storage

| Volume | Purpose |
|---|---|
| `postgres_data` | PostgreSQL database persistence. |
| `chroma_data` | Vector data, uploaded files and model cache. |

```text
/srv/data/
├── uploads/
├── chroma/
└── huggingface/
```

The existing external ChromaDB volume name is preserved
for compatibility with previously stored application data.

---

## 9. API Reference

Interactive Swagger documentation:

http://localhost:8001/api/docs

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
| GET | `/api/conversations/{conversation_id}/messages` | Retrieve conversation history. |
| POST | `/api/feedback` | Submit user feedback. |

### Administration

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/admin/metrics` | Retrieve administrative metrics. |
| GET | `/api/admin/guardrails` | Retrieve guardrail event summaries. |
| GET | `/api/approvals` | Retrieve approval requests. |
| POST | `/api/approvals/{approval_id}/decision` | Record an approval or rejection. |

### Health Checks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health/live` | Verify application liveness. |
| GET | `/health/ready` | Verify PostgreSQL connectivity. |

---

## 10. Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Docker Desktop or Docker Engine with Compose
- Ollama
- Groq API key for optional cloud inference or public demo

### Step 1 — Clone the Repository

```bash
git clone https://github.com/Anilreddyveeraiahgari/AXIOM-Enterprise-AI.git
cd AXIOM-Enterprise-AI
```

### Step 2 — Create a Virtual Environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The virtual environment is used for local development
and integration testing. Docker provides the application
runtime environment.

### Step 3 — Configure Environment Variables

```bash
cp .env.example .env
```

Example configuration:

```env
APP_ENV=development

# PostgreSQL
POSTGRES_PASSWORD=YOUR_SECURE_PASSWORD
DATABASE_URL=postgresql://axiom:YOUR_SECURE_PASSWORD@127.0.0.1:5433/axiom_ai

# Authentication
JWT_SECRET=YOUR_RANDOM_SECRET
JWT_ISSUER=axiom-ai
JWT_AUDIENCE=axiom-api
JWT_EXPIRE_MINUTES=30

# Local LLM
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_CHAT_MODEL=qwen3:4b

# Groq
GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-120b

# Vector Search
VECTOR_PROVIDER=chroma
MIN_RELEVANCE=0.25

# Storage
AXIOM_DATA_DIR=./data
HF_HOME=./data/huggingface

# HITL
HITL_ENABLED=true

# Observability
RIUS_DISABLED=true
RIUS_CAPTURE_CONTENT=false
```

Generate a secure password or secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Generate separate values for PostgreSQL and JWT.
The PostgreSQL password must match DATABASE_URL.

Docker Compose automatically configures the internal
PostgreSQL and Ollama connection addresses.

Never commit the actual `.env` file.

### Step 4 — Configure Ollama

Start the Ollama service and download the local model:

```bash
ollama pull qwen3:4b
ollama list
```

Verify the service:

```bash
curl http://127.0.0.1:11434/api/tags
```

### Step 5 — Prepare Persistent Storage

```bash
docker volume inspect atlas-enterprise-ai_chroma_data \
>/dev/null 2>&1 || \
docker volume create atlas-enterprise-ai_chroma_data
```

### Step 6 — Start the Application

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Docker Compose starts FastAPI and PostgreSQL with
persistent storage.

### Step 7 — Initialize PostgreSQL

```bash
for file in infra/migrations/*.sql; do
  docker compose exec -T postgres \
    psql -v ON_ERROR_STOP=1 -U axiom -d axiom_ai < "$file" \
    || break
done
```

Verify the database tables:

```bash
docker compose exec postgres \
psql -U axiom -d axiom_ai -c '\dt'
```

### Step 8 — Verify Application Health

```bash
curl -fsS http://127.0.0.1:8001/health/live
curl -fsS http://127.0.0.1:8001/health/ready
```

Expected responses:

```json
{"status":"alive"}
```

```json
{"status":"ready"}
```

The readiness endpoint verifies PostgreSQL connectivity,
not every application or AI dependency.

### Application URLs

| Service | URL |
|---|---|
| Local Application | http://localhost:8001 |
| API Documentation | http://localhost:8001/api/docs |
| Liveness | http://localhost:8001/health/live |
| Readiness | http://localhost:8001/health/ready |
| Public Demo | https://axiom-ai-demo.streamlit.app/ |

### Docker Management

```bash
# View containers
docker compose ps

# View application logs
docker compose logs -f api

# View database logs
docker compose logs -f postgres

# Restart the application
docker compose restart api

# Rebuild the application
docker compose up -d --build

# Stop containers without deleting volumes
docker compose down
```

Preserve persistent volumes containing application data.

---

## 11. Public Deployment

The public AXIOM demonstration is deployed using
Streamlit Community Cloud and Groq API inference.

### Public Application

https://axiom-ai-demo.streamlit.app/

### Public Workflow

```text
User Browser
    |
Streamlit Workspace
    |
Document Processing
    |
Sentence Transformers
    |
ChromaDB Retrieval
    |
LangGraph RAG Workflow
    |
Groq GPT-OSS 120B
    |
Answer and Supporting Sources
```

The public demo uses isolated session identifiers for
document retrieval and conversation context.

It supports guest access without requiring the locally
hosted FastAPI server, PostgreSQL database or Ollama service.

Cloud inference credentials are configured using
deployment secrets rather than committed source files.

Public demo storage is not guaranteed to persist across
application restarts or redeployments.

---

## 12. Testing and Validation

Start the local application before executing integration tests.

```bash
export PYTHONPATH="$PWD/backend"

python -m pip check
python -m compileall -q backend tests

python -m tests.test_guest_api
python -m tests.test_security
python -m tests.test_authenticated_rag
python -m tests.test_rag_memory
```

### Test Modules

| File | Responsibility |
|---|---|
| `test_guest_api.py` | Guest sessions, document operations and workspace functionality. |
| `test_security.py` | Authentication, document ownership, user isolation and administrative restrictions. |
| `test_authenticated_rag.py` | Authenticated chat and RAG API requests. |
| `test_rag_memory.py` | Conversation continuity and persistent message history. |

### Verified Test Results

| Validation | Status |
|---|---|
| Python compilation | Passed |
| Docker image build | Passed |
| FastAPI container startup | Passed |
| PostgreSQL container startup | Passed |
| Database readiness | Passed |
| Guest API tests | Passed |
| Authentication and identity verification | Passed |
| Private document upload | Passed |
| Authorized document retrieval | Passed |
| Cross-user document isolation | Passed |
| Authenticated chat API | Passed |
| Cross-user conversation restrictions | Passed |
| Anonymous access restrictions | Passed |
| Administrative access restrictions | Passed |
| Conversation continuity | Passed |
| Persistent conversation history | Passed |
| Public demo document ingestion | Passed |
| Public demo grounded sample answers | Passed |

Authenticated RAG and conversation-memory tests completed
successfully at the API level. The latest authenticated
test returned no relevant evidence; grounded answer accuracy
requires a further test with relevant uploaded documents.

---

## 13. Security, Guardrails and HITL

### Security Controls

| Control | Implementation |
|---|---|
| Authentication | JWT-based authenticated API access. |
| Password Security | Password hashing with Argon2 support. |
| Authorization | Principal and resource ownership validation. |
| Document Isolation | Tenant and owner-based semantic retrieval filtering. |
| Conversation Isolation | Ownership validation for conversation access. |
| Upload Validation | Supported formats, size limits and parsing checks. |
| Input Guardrails | Deterministic input validation. |
| Output Guardrails | Checks for selected sensitive or unsafe output patterns. |
| Administrative Access | Protected administrative API endpoints. |
| Secret Management | Environment variables and deployment secrets. |
| Container Networking | Local loopback-bound application and database ports. |

### Human-in-the-Loop Workflow

```mermaid
flowchart LR
    A[User Request]
    B{Approval Required}
    C[Normal RAG Workflow]
    D[Pending Approval]
    E[Administrator Review]
    F[Approval Recorded]
    G[Rejection Recorded]

    A --> B
    B -->|No| C
    B -->|Yes| D
    D --> E
    E -->|Approve| F
    E -->|Reject| G
```

Approval decisions are recorded in PostgreSQL.
External actions are not automatically executed after approval.

### Observability

The application contains tracing utilities, audit events,
feedback records and protected metrics endpoints.

External tracing is optional and disabled in the example
local configuration.

### Operational Boundaries

- Public demo documents should be non-confidential.
- Retrieved public demo passages may be sent to Groq.
- Scanned PDFs without extractable text require OCR support.
- Local integration tests do not constitute a production security audit.
- Document-grounded generation does not guarantee factual accuracy.

---

## 14. Continuous Integration

GitHub Actions workflow:

```text
.github/workflows/ci.yml
```

```mermaid
flowchart LR
    A[Code Changes]
    B[GitHub Repository]
    C[GitHub Actions]
    D[Python Environment]
    E[Dependency Validation]
    F[Python Compilation]
    G[Docker Image Build]

    A --> B --> C --> D --> E --> F --> G
```

The configured CI workflow validates dependencies,
Python compilation and container builds.

Runtime integration tests require a running application,
initialized PostgreSQL database and available LLM provider.
They are executed separately from the build-only CI workflow.

Public application deployment is managed separately through
Streamlit Community Cloud.

---

## 15. Credits and License

AXIOM AI is an adapted and extended implementation based on:

[ATLAS Enterprise AI](https://github.com/entbappy/ATLAS-Enterprise-AI)

The AXIOM implementation includes local LLM integration,
ChromaDB retrieval, a redesigned enterprise workspace,
local PostgreSQL containerization, Groq integration and
public Streamlit deployment.

See the repository's license files and upstream attribution
for applicable licensing terms.

## Author

**Anil Reddy Veeraiahgari**

[GitHub Profile](https://github.com/Anilreddyveeraiahgari)

---

**AXIOM Enterprise AI**

Enterprise Document Intelligence · Retrieval-Augmented Generation ·
LangGraph · Local LLMs · Secure Knowledge Retrieval
