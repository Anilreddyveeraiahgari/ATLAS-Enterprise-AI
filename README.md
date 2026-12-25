
# AXIOM Enterprise AI

## Enterprise Document Intelligence & Knowledge Assistant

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

## 1. Overview & Live Demo

**Live Application:** [AXIOM AI](https://axiom-ai-demo.streamlit.app/)

**Repository:** [AXIOM Enterprise AI](https://github.com/Anilreddyveeraiahgari/AXIOM-Enterprise-AI)

AXIOM AI is a full-stack enterprise document intelligence
and knowledge assistant powered by Retrieval-Augmented
Generation (RAG).

The application enables users to upload documents, perform
semantic searches, retrieve relevant information and generate
context-aware responses using organizational knowledge.

It integrates Large Language Models (LLMs), LangGraph
orchestration, vector search, persistent conversation memory,
authentication, AI guardrails, human-in-the-loop approvals
and observability utilities.

The system provides a complete local application using
FastAPI and Docker Compose, alongside a public demonstration
deployed on Streamlit Community Cloud.

---

## 2. Key Features

| Feature | Description |
|---|---|
| Document Intelligence | Extracts, processes, chunks and indexes uploaded documents. |
| Retrieval-Augmented Generation | Retrieves supporting document evidence before generating responses. |
| Semantic Search | Uses text embeddings and vector similarity for relevant document retrieval. |
| Multi-Provider LLM | Supports Ollama and Groq inference. |
| LangGraph Orchestration | Coordinates retrieval, response generation and validation. |
| Guest Workspace | Provides temporary document uploads and conversations without registration. |
| Private Workspace | Provides authenticated access to private documents and conversations. |
| Conversation Memory | Maintains conversational context for follow-up questions. |
| Source Citations | Returns supporting document titles, excerpts and available page references. |
| Conflict Handling | Instructs local models to report conflicting document evidence. |
| JWT Authentication | Secures authenticated application endpoints. |
| User Isolation | Restricts document retrieval and conversation access by ownership. |
| AI Guardrails | Applies deterministic input and output checks. |
| Human-in-the-Loop | Records administrative approval and rejection decisions. |
| Observability | Provides tracing utilities, audit records and administrative metrics. |
| Persistent Storage | Uses PostgreSQL and ChromaDB. |
| Containerization | Supports consistent execution using Docker Compose. |
| Continuous Integration | Validates application changes using GitHub Actions. |
| Public Deployment | Provides an interactive Streamlit portfolio demonstration. |

### Supported Document Formats

- PDF — Portable Document Format
- DOCX — Microsoft Word
- TXT — Plain text
- MD — Markdown

Authenticated document processing configuration:

- Maximum upload size: 10 MiB
- Maximum PDF length: 100 pages
- Chunk size: 1,200 characters
- Chunk overlap: 180 characters

The public demonstration applies the following limits:

- Maximum upload size: 10 MiB per document
- Maximum documents: 3 per session
- Maximum chunks: 300 per document
- Maximum chat requests: 20 per session

### Sample Datasets

The repository includes fictional enterprise policy documents
for testing document ingestion, retrieval and grounded responses.

| Dataset | Format | Example Information |
|---|---|---|
| [Employee Leave Policy](datasets/employee_leave_policy.txt) | TXT | Annual leave, sick leave and approvals |
| [Remote Work Policy](datasets/remote_work_policy.pdf) | PDF | Remote work eligibility |
| [Travel Policy](datasets/travel_policy.docx) | DOCX | Meal and accommodation allowances |
| [IT Security Policy](datasets/it_security_policy.md) | MD | Authentication and incident reporting |

These documents are fictional and intended for demonstration.

---

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI, Uvicorn, Pydantic Settings |
| Local Frontend | HTML, CSS, JavaScript, Jinja2 |
| Public Frontend | Streamlit |
| Local LLM Runtime | Ollama |
| Local Model | Qwen3:4B |
| Cloud Inference | Groq |
| Public Model | OpenAI GPT-OSS 120B |
| AI Orchestration | LangGraph |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Relational Database | PostgreSQL 16 |
| Database Driver | Psycopg |
| Document Processing | pypdf, python-docx |
| Authentication | JWT, PyJWT |
| Password Security | pwdlib, Argon2 |
| HTTP Communication | HTTPX, Fetch API |
| Observability | Application tracing, RIUS utilities |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |
| Public Hosting | Streamlit Community Cloud |
| Testing | Python integration and security tests |

---

## 4. System Architecture & RAG Workflow

### System Architecture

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
        EMB[Sentence Transformers]
        VDB[(ChromaDB)]
        RAG[LangGraph RAG Workflow]
        GUARD[Input and Output Guardrails]
        LLM[LLM Provider]
        OLL[Ollama Qwen3 4B]
        GR[Optional Groq]
        MEM[Conversation Memory]
        DB[(PostgreSQL 16)]
        HITL[Audit Metrics and Approvals]

        UI --> API
        API --> G
        G --> GS[Guest Keyword Retrieval]
        GS --> OLL

        API --> A
        A --> AUTH
        AUTH --> ING
        ING --> EMB --> VDB

        AUTH --> GUARD --> RAG
        RAG --> VDB
        RAG --> LLM
        LLM --> OLL
        LLM --> GR
        OLL --> GUARD
        GR --> GUARD

        RAG --> MEM --> DB
        AUTH --> DB
        API --> HITL --> DB
    end

    subgraph PUBLIC[Streamlit Community Cloud]
        ST[Streamlit Workspace]
        SI[Document Processing]
        SE[Sentence Transformers]
        SV[(Demo ChromaDB)]
        SG[LangGraph RAG]
        SL[Groq GPT OSS 120B]
        SM[Session Memory]

        ST --> SI --> SE --> SV
        ST --> SG
        SG --> SV
        SG --> SL
        SG --> SM
        SL --> ST
    end

    U --> UI
    U --> ST
```

The local application and public demonstration use the same
document intelligence approach with separate deployment and
storage configurations.

### Document Ingestion

```mermaid
flowchart LR
    A[Document Upload]
    B[Validation]
    C[Text Extraction]
    D[Chunking]
    E[Embeddings]
    F[Metadata]
    G[(ChromaDB)]

    A --> B --> C --> D --> E --> F --> G
```

1. Validate uploaded files.
2. Extract readable document text.
3. Divide text into overlapping chunks.
4. Generate semantic embeddings.
5. Associate document ownership and source metadata.
6. Store embeddings and chunks in ChromaDB.

### Question Answering

```mermaid
flowchart TD
    A[User Question]
    B[Input Guardrails]
    C[Conversation Context]
    D[Authorized Retrieval]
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

Conversation history provides context for follow-up questions
but is not treated as authoritative document evidence.

Retrieved documents are treated as untrusted data rather
than executable instructions.

The local guest workspace uses lightweight keyword retrieval
over temporary documents and fictional sample policies.

---

## 5. Project Structure & File Documentation

### Project Structure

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
├── demo/
│   ├── streamlit_app.py
│   └── requirements.txt
│
├── datasets/
│   ├── employee_leave_policy.txt
│   ├── remote_work_policy.pdf
│   ├── travel_policy.docx
│   └── it_security_policy.md
│
├── scripts/
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── requirements.txt
└── README.md
```

The public deployment uses `demo/streamlit_app.py` and `demo/requirements.txt`.

### Backend Files

| File | Responsibility |
|---|---|
| `__init__.py` | Initializes the application package. |
| `main.py` | FastAPI entry point, frontend serving, API routes, health checks and administration. |
| `auth.py` | Registration, login, password verification and JWT authentication. |
| `config.py` | Environment variables and centralized application configuration. |
| `db.py` | PostgreSQL connections, transactions and audit operations. |
| `demo_context.py` | Application principal and authorization context. |
| `graph.py` | LangGraph retrieval, generation and validation workflow. |
| `llm_client.py` | Unified LLM provider selection. |
| `ollama_client.py` | Local Ollama inference and final answer generation. |
| `groq_client.py` | Groq API inference. |
| `guardrails.py` | Deterministic input and output validation. |
| `guest_routes.py` | Guest sessions, uploads, search, chat and workspace reset. |
| `local_embeddings.py` | Semantic embedding generation. |
| `local_ingest.py` | File validation, text extraction, chunking and indexing. |
| `local_routes.py` | Authenticated document upload and semantic search. |
| `local_vector.py` | ChromaDB operations and ownership-aware retrieval. |
| `memory.py` | Persistent conversation history and ownership validation. |
| `observability.py` | Tracing and observability utilities. |
| `rag.py` | Exposes the graph-based RAG workflow. |

### Frontend Files

| File | Responsibility |
|---|---|
| `workspace.html` | Primary interface for chat, authentication, documents and navigation. |
| `dashboard.html` | Dashboard-related application template. |
| `workspace.js` | API communication, authentication and dynamic interface updates. |
| `workspace.css` | Primary AXIOM workspace styling. |
| `styles.css` | General application styling. |
| `unified.css` | Shared interface styles. |
| `dashboard.css` | Dashboard-related styling. |
| `streamlit_app.py` | Public demo interface, uploads, RAG, session management and chat. |
| `.streamlit/config.toml` | Public application theme configuration. |

### Infrastructure Files

| File | Responsibility |
|---|---|
| `Dockerfile` | Defines the Python application container. |
| `compose.yaml` | Configures FastAPI, PostgreSQL and persistent volumes. |
| `requirements.txt` | Defines Python dependencies. |
| `.env.example` | Example environment configuration without private credentials. |
| `.gitignore` | Excludes secrets and generated files. |
| `.dockerignore` | Excludes unnecessary Docker build files. |
| `ci.yml` | GitHub Actions continuous integration workflow. |
| `001_users.sql` | Creates user account records. |
| `002_conversations.sql` | Creates conversation records and indexes. |
| `003_application_tables.sql` | Creates remaining application tables. |
| `scripts/` | Development and operational scripts. |

---

## 6. Database & Storage

### PostgreSQL

PostgreSQL 16 runs locally using Docker Compose.

| Table | Purpose |
|---|---|
| `users` | User accounts and authentication records. |
| `conversations` | Conversation ownership and metadata. |
| `chat_messages` | Persistent user and assistant messages. |
| `documents` | Relational document catalog records. |
| `approvals` | Human-in-the-loop approval requests and decisions. |
| `feedback` | User feedback records. |
| `audit_events` | Security and application audit records. |

### ChromaDB

ChromaDB stores:

- Semantic embeddings
- Document chunks
- Tenant and owner identifiers
- Document identifiers and titles
- Page references
- Chunk indexes

Authenticated document uploads index chunks in ChromaDB and register document metadata in PostgreSQL. Failed uploads trigger cleanup of indexed chunks and saved files.

### Persistent Docker Storage

| Volume | Purpose |
|---|---|
| `postgres_data` | Persistent PostgreSQL database files. |
| `chroma_data` | Vector database, uploaded documents and embedding model cache. |

```text
/srv/data/
├── uploads/
├── chroma/
└── huggingface/
```

The external ChromaDB volume name is retained for compatibility
with existing application data.

Public demo storage is separate and is not guaranteed to
persist across cloud application restarts.

---

## 7. API Reference

**Swagger Documentation:** http://localhost:8001/api/docs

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

## 8. Installation & Deployment

### Prerequisites

- Python 3.12
- Git
- Docker with Docker Compose
- Ollama
- Groq API key for optional cloud inference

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

### Step 3 — Configure Environment Variables

```bash
cp .env.example .env
```

Example configuration:

```env
APP_ENV=development

# PostgreSQL
POSTGRES_PASSWORD=YOUR_PASSWORD
DATABASE_URL=postgresql://axiom:YOUR_PASSWORD@127.0.0.1:5433/axiom_ai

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

# Persistent Storage
AXIOM_DATA_DIR=./data
HF_HOME=./data/huggingface

# HITL
HITL_ENABLED=true

# Observability
RIUS_DISABLED=true
RIUS_CAPTURE_CONTENT=false
```

Generate secure credentials using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Generate separate values for PostgreSQL and JWT.
Use the same PostgreSQL password in POSTGRES_PASSWORD
and DATABASE_URL.

Never commit actual credentials or the `.env` file.

### Step 4 — Configure Ollama

Ensure the Ollama service is running.

```bash
ollama pull qwen3:4b
ollama list
```

Verify connectivity:

```bash
curl http://127.0.0.1:11434/api/tags
```

### Step 5 — Prepare Persistent Storage

```bash
docker volume inspect atlas-enterprise-ai_chroma_data \
>/dev/null 2>&1 || \
docker volume create atlas-enterprise-ai_chroma_data
```

### Step 6 — Start Docker Containers

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

### Step 7 — Initialize PostgreSQL

```bash
for file in infra/migrations/*.sql; do
  docker compose exec -T postgres \
    psql -v ON_ERROR_STOP=1 -U axiom -d axiom_ai < "$file" \
    || break
done
```

Verify tables:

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
# Container status
docker compose ps

# Application logs
docker compose logs -f api

# Database logs
docker compose logs -f postgres

# Restart application
docker compose restart api

# Rebuild application
docker compose up -d --build

# Stop containers while preserving volumes
docker compose down
```

### Deployment Configuration

| Component | Local Application | Public Demonstration |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Streamlit |
| Backend | FastAPI | Streamlit with shared RAG modules |
| LLM | Ollama | Groq |
| Vector Database | ChromaDB | ChromaDB |
| Relational Database | PostgreSQL | Not required |
| Authentication | JWT | Guest session |
| Conversation Memory | PostgreSQL | Session-based |
| Hosting | Docker Compose | Streamlit Community Cloud |

The public application operates independently of the local
PostgreSQL database and Ollama server.

Its Groq credentials are managed through deployment secrets.

---

## 9. Security, Testing & Continuous Integration

### Security Controls

| Control | Implementation |
|---|---|
| Authentication | JWT-based authenticated access. |
| Password Security | Password hashing with Argon2 support. |
| Authorization | Principal and resource ownership validation. |
| Document Isolation | Tenant and owner-aware semantic retrieval. |
| Conversation Isolation | Conversation ownership validation. |
| File Validation | Format, upload size and content parsing checks. |
| Input Guardrails | Deterministic request validation. |
| Output Guardrails | Checks for selected sensitive or unsafe output patterns. |
| Administrative Access | Protected administrative endpoints. |
| Secret Management | Environment variables and deployment secrets. |
| Container Networking | Local loopback-bound application and database ports. |

### Human-in-the-Loop

```mermaid
flowchart LR
    A[User Request]
    B{Approval Required}
    C[Normal RAG Workflow]
    D[Pending Approval]
    E[Administrator Review]
    F[Approved]
    G[Rejected]

    A --> B
    B -->|No| C
    B -->|Yes| D --> E
    E -->|Approve| F
    E -->|Reject| G
```

Approval decisions are stored in PostgreSQL.
External actions are not automatically executed after approval.

### Observability

Application observability includes:

- Tracing utilities
- Audit events
- Guardrail event summaries
- User feedback records
- Administrative metrics

External tracing is optional and disabled in the example
configuration.

### Testing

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

### Test Files

| File | Responsibility |
|---|---|
| `test_guest_api.py` | Guest sessions and workspace functionality. |
| `test_security.py` | Authentication, authorization, document and conversation isolation. |
| `test_authenticated_rag.py` | Authenticated chat and RAG API requests. |
| `test_rag_memory.py` | Conversation continuity and persistent message history. |

### Verified Test Results

| Validation | Status |
|---|---|
| Python compilation | Passed |
| Docker image build | Passed |
| Application startup | Passed |
| PostgreSQL connectivity | Passed |
| Guest API tests | Passed |
| Authentication and security tests | Passed |
| Private document upload | Passed |
| PostgreSQL document synchronization | Passed |
| Authorized document retrieval | Passed |
| Cross-user document isolation | Passed |
| Authenticated chat API | Passed |
| Cross-user conversation restrictions | Passed |
| Administrative access restrictions | Passed |
| Conversation continuity | Passed |
| Persistent conversation history | Passed |
| Public demo document ingestion | Passed |
| Public demo sample policy answers | Passed |

Authenticated chat and memory tests passed at the API level.
The latest authenticated RAG test returned no supporting
evidence; grounded answer accuracy requires further testing
with relevant uploaded documents.

### Continuous Integration

GitHub Actions workflow:

```text
.github/workflows/ci.yml
```

```mermaid
flowchart LR
    A[Code Changes]
    B[GitHub Repository]
    C[GitHub Actions]
    D[Dependency Validation]
    E[Python Compilation]
    F[Docker Image Build]

    A --> B --> C --> D --> E --> F
```

The CI workflow validates dependencies, Python compilation
and Docker builds.

Runtime integration tests are executed separately against
a running application and database.

### Operational Notes

The public demo should only be used with non-confidential
documents because retrieved passages may be sent to Groq.

Scanned PDFs require additional OCR support. Document-grounded
answers are not guaranteed to be factually correct, and local
security tests do not constitute a production security audit.

---

## 10. Credits & License

AXIOM AI is an adapted and extended implementation based on:

[ATLAS Enterprise AI](https://github.com/entbappy/ATLAS-Enterprise-AI)

The AXIOM implementation includes local LLM integration,
ChromaDB retrieval, enterprise workspace development,
local PostgreSQL containerization, Groq integration,
application reorganization and public Streamlit deployment.

See the repository's license files and upstream attribution
for applicable licensing terms.

**Author:** Anil Reddy Veeraiahgari

[GitHub Profile](https://github.com/Anilreddyveeraiahgari)

---

**AXIOM Enterprise AI — Enterprise Document Intelligence**
