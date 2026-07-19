# Qdrant Deploy (RAG Vector Store)

A minimal repository to self‑host Qdrant for vector storage used in Retrieval‑Augmented Generation (RAG). It does **not** include LLM serving.

## Prerequisites
- Docker Engine + Docker‑Compose plugin
- Python 3.10+ (for the FastAPI/Gradio API)
- (Optional) `make` or shell for running helper scripts

## Quick start
1. **Clone & prepare**
   ```bash
   git clone https://github.com/yourorg/qdrant-deploy.git
   cd qdrant-deploy
   cp .env.example .env   # edit if needed
   ```
2. **Start Qdrant**
   ```bash
   bash scripts/up_qdrant.sh   # Docker compose up -d and wait for health
   ```
3. **Create a collection** (default settings from `.env`)
   ```bash
   bash scripts/create_collection.sh
   ```
4. **Run the API server**
   ```bash
   pip install -U "pydantic>=1.10.0" prometheus-client python-dotenv
   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```
5. **Optional: launch Gradio UI**
   ```bash
   python -m src.gradio_app
   ```

## Architecture Diagram
```mermaid
flowchart LR
    subgraph Client
        UI[Gradio UI / FastAPI Swagger] -->|HTTP| API[Lớp API (FastAPI)]
    end
    API --> RateLimit[Redis Rate Limiter]
    RateLimit --> APIHandlers[Handler API]
    APIHandlers --> Retrieve[Service Truy xuất]
    APIHandlers --> Ingest[Service Đưa dữ liệu]
    Retrieve --> Qdrant[Kho vector Qdrant]
    Ingest --> Embedding[Mô hình Embedding]
    Embedding --> Qdrant
    Qdrant --> Redis[Redis (rate‑limit storage)]
    API --> Prometheus[Prometheus Exporter]
    Prometheus --> Grafana[Dashboard Grafana]
    subgraph DockerCompose[Docker‑Compose (dev)]
        DockerQdrant["qdrant:6333/6334"]
        DockerRedis["redis:6379"]
        DockerApp["app:8000"]
    end
    DockerQdrant --> Qdrant
    DockerRedis --> Redis
    DockerApp --> API
    subgraph HelmChart[Helm (k8s prod)]
        K8sQdrant["qdrant Deployment"]
        K8sRedis["redis Deployment"]
        K8sApp["app Deployment"]
        Ingress[Ingress + TLS (cert‑manager)]
    end
    K8sQdrant --> Qdrant
    K8sRedis --> Redis
    K8sApp --> API
    Ingress --> K8sApp
    subgraph CI[GitHub Actions]
        Build[Build Docker Images]
        Scan[Security Scan (SAST/DAST)]
        Publish[Push to Registry]
        HelmDeploy[Helm install/upgrade]
    end
    Build --> Scan --> Publish --> HelmDeploy
```

## Architecture Evaluation (Vietnamese)
| **Khía cạnh** | **Mạnh** | **Yếu / Rủi ro** | **Kiến nghị** |
|---------------|----------|-------------------|---------------|
| **Modularity** | Rõ ràng: API ↔ middleware ↔ services ↔ kho vector | Embedding chạy trong cùng process, có thể gây nghẽn CPU | Tách embedding ra micro‑service riêng (gRPC) |
| **Scalability** | Rate‑limiting phân tán qua Redis, hỗ trợ scale ngang | Bí mật (`API_KEY`, mật khẩu Redis) lưu trong `.env` | Dùng Kubernetes Secrets hoặc Vault |
| **Observability** | Export metrics tới Prometheus, Grafana dashboard có sẵn | Chỉ có counter đơn, thiếu histogram latency và error rate | Thêm histogram latency, counter lỗi, cấu hình alert |
| **Infrastructure as Code** | Docker‑Compose cho dev, Helm chart cho prod (Ingress + TLS) | Helm chart hard‑code tag image, phải cập nhật thủ công | Tham số hoá `{{ .Values.image.tag }}`, đưa tag từ CI pipeline |
| **Security** | API‑key đơn giản, TLS cho truy cập ngoài | API‑key chỉ là header, chưa có RBAC / OAuth | Tích hợp OAuth2/OpenID Connect hoặc JWT validation qua API‑gateway |
| **CI/CD** | GitHub Actions chạy SAST/DAST trước khi publish | Chưa có smoke test tự động sau Helm install | Thêm bước kiểm thử tích hợp trong pipeline |
| **Reliability** | Graceful shutdown chưa triển khai đầy đủ | Nguy cơ rò rỉ tài nguyên khi redeploy | Thêm `lifespan` events của FastAPI để đóng kết nối sạch |
| **Production Readiness** | Ingress + cert‑manager tự động lấy cert Let’s Encrypt | Thiếu health‑check probe cho container K8s | Thêm readiness/liveness probes cho API, Redis, Qdrant |
| **Documentation** | README có hướng dẫn nhanh | Kiến trúc chưa được đưa vào README | Nhúng diagram và bảng đánh giá vào README |

## /src 
 agent-saas-product/
│
├── 📁 src/
│   │
│   ├── 📁 rag_service/                     # RAG (STABLE - đừng động)
│   │   ├── __init__.py
│   │   ├── main.py                         # RAG API
│   │   │
│   │   ├── 📁 embedding/
│   │   │   ├── __init__.py
│   │   │   ├── embedding_service.py
│   │   │   ├── embedder.py
│   │   │   └── cache.py
│   │   │
│   │   ├── 📁 ingest/
│   │   │   ├── __init__.py
│   │   │   ├── document_processor.py
│   │   │   ├── parser.py
│   │   │   ├── loader.py
│   │   │   └── chunker.py
│   │   │
│   │   ├── 📁 retrieve/
│   │   │   ├── __init__.py
│   │   │   ├── retriever.py
│   │   │   ├── ranker.py
│   │   │   └── filters.py
│   │   │
│   │   ├── 📁 storage/
│   │   │   ├── __init__.py
│   │   │   ├── qdrant_client.py
│   │   │   └── persistence.py
│   │   │
│   │   ├── 📁 api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py
│   │   │   └── schemas.py
│   │   │
│   │   └── 📁 config/
│   │       ├── __init__.py
│   │       └── settings.py
│   │
│   ├── 📁 agent_service/                   # AGENT (NEW)
│   │   ├── __init__.py
│   │   ├── main.py                         # Agent API
│   │   │
│   │   ├── 📁 core/
│   │   │   ├── __init__.py
│   │   │   ├── agent.py
│   │   │   ├── agent_config.py
│   │   │   ├── agent_state.py
│   │   │   └── agent_types.py
│   │   │
│   │   ├── 📁 orchestration/
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py
│   │   │   ├── execution_engine.py
│   │   │   ├── task_manager.py
│   │   │   └── workflow_manager.py
│   │   │
│   │   ├── 📁 tools/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── registry.py
│   │   │   │
│   │   │   ├── 📁 rag_tools/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── search_tool.py      # Call RAG service
│   │   │   │   ├── summarize_tool.py
│   │   │   │   └── citation_tool.py
│   │   │   │
│   │   │   └── 📁 utility_tools/
│   │   │       ├── __init__.py
│   │   │       ├── formatter.py
│   │   │       └── validator.py
│   │   │
│   │   ├── 📁 memory/
│   │   │   ├── __init__.py
│   │   │   ├── memory_manager.py
│   │   │   ├── short_term.py
│   │   │   ├── long_term.py
│   │   │   └── vector_memory.py
│   │   │
│   │   ├── 📁 reasoning/
│   │   │   ├── __init__.py
│   │   │   ├── reasoning_engine.py
│   │   │   ├── planning.py
│   │   │   └── reflection.py
│   │   │
│   │   ├── 📁 llm/
│   │   │   ├── __init__.py
│   │   │   ├── llm_provider.py
│   │   │   ├── ollama_provider.py
│   │   │   ├── claude_provider.py
│   │   │   ├── prompt_manager.py
│   │   │   └── token_counter.py
│   │   │
│   │   ├── 📁 monitoring/
│   │   │   ├── __init__.py
│   │   │   ├── logger.py
│   │   │   ├── metrics.py
│   │   │   ├── tracer.py
│   │   │   └── health.py
│   │   │
│   │   ├── 📁 caching/
│   │   │   ├── __init__.py
│   │   │   ├── cache_manager.py
│   │   │   └── redis_cache.py
│   │   │
│   │   ├── 📁 persistence/
│   │   │   ├── __init__.py
│   │   │   ├── repository.py
│   │   │   ├── agent_run_repo.py
│   │   │   └── feedback_repo.py
│   │   │
│   │   ├── 📁 error_handling/
│   │   │   ├── __init__.py
│   │   │   ├── exceptions.py
│   │   │   ├── error_handler.py
│   │   │   └── recovery.py
│   │   │
│   │   ├── 📁 optimization/
│   │   │   ├── __init__.py
│   │   │   ├── performance.py
│   │   │   ├── cost_optimizer.py
│   │   │   └── parallelizer.py
│   │   │
│   │   ├── 📁 api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py
│   │   │   ├── schemas.py
│   │   │   └── dependencies.py
│   │   │
│   │   ├── 📁 config/
│   │   │   ├── __init__.py
│   │   │   ├── settings.py
│   │   │   └── defaults.py
│   │   │
│   │   ├── 📁 tests/
│   │   │   ├── __init__.py
│   │   │   ├── unit/
│   │   │   ├── integration/
│   │   │   └── fixtures/
│   │   │
│   │   ├── agent_factory.py
│   │   └── constants.py
│   │
│   ├── 📁 gateway_service/                 # UNIFIED GATEWAY
│   │   ├── __init__.py
│   │   ├── main.py
│   │   │
│   │   ├── 📁 api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py                 # Routes to RAG + Agent
│   │   │   ├── schemas.py
│   │   │   └── auth.py
│   │   │
│   │   ├── 📁 services/
│   │   │   ├── __init__.py
│   │   │   ├── rag_client.py             # Call RAG service
│   │   │   ├── agent_client.py           # Call Agent service
│   │   │   └── orchestrator.py           # Coordinate RAG + Agent
│   │   │
│   │   └── 📁 config/
│   │       ├── __init__.py
│   │       └── settings.py
│   │
│   ├── 📁 shared/                          # SHARED CODE
│   │   ├── __init__.py
│   │   ├── 📁 models/
│   │   │   ├── __init__.py
│   │   │   ├── document.py
│   │   │   ├── agent.py
│   │   │   └── user.py
│   │   │
│   │   ├── 📁 database/
│   │   │   ├── __init__.py
│   │   │   ├── session.py
│   │   │   ├── base.py
│   │   │   └── repository.py
│   │   │
│   │   ├── 📁 utils/
│   │   │   ├── __init__.py
│   │   │   ├── logger.py
│   │   │   ├── validators.py
│   │   │   └── helpers.py
│   │   │
│   │   └── 📁 exceptions/
│   │       ├── __init__.py
│   │       └── custom.py
│   │
│   ├── 📁 frontend/                        # UI (keep as is)
│   │   └── (React/Gradio)
│   │
│   └── __init__.py
│
├── 📁 infrastructure/
│   ├── 📁 docker/
│   │   ├── Dockerfile.rag
│   │   ├── Dockerfile.agent
│   │   ├── Dockerfile.gateway
│   │   └── Dockerfile.frontend
│   │
│   ├── 📁 kubernetes/
│   │   ├── rag-service.yaml
│   │   ├── agent-service.yaml
│   │   └── gateway-service.yaml
│   │
│   ├── 📁 nginx/
│   │   └── nginx.conf
│   │
│   └── 📁 monitoring/
│       ├── prometheus.yml
│       └── grafana-dashboard.json
│
├── 📁 tests/
│   ├── 📁 integration/
│   │   ├── test_rag_flow.py
│   │   ├── test_agent_flow.py
│   │   └── test_rag_agent_integration.py
│   │
│   └── 📁 e2e/
│       └── test_full_workflow.py
│
├── 📁 docs/
│   ├── RAG.md                              # RAG documentation
│   ├── AGENT.md                            # Agent documentation
│   ├── INTEGRATION.md                      # RAG + Agent integration
│   └── API.md
│
├── docker-compose.yml                      # Orchestrate all services
├── docker-compose.dev.yml
├── Makefile
├── README.md
├── .env.example
└── pyproject.toml




## Common commands
- `bash scripts/health_qdrant.sh` – check Qdrant health
- `bash scripts/logs_qdrant.sh` – view container logs
- `bash scripts/down_qdrant.sh` – stop Qdrant services

## API reference (FastAPI)
- `GET  /api/v1/health`
- `POST /api/v1/ingest` – raw‑text ingest
- `POST /api/v1/ingest/file` – file upload ingest
- `POST /api/v1/retrieval/search` – semantic search
- `GET  /api/v1/collections` – list collections
- `GET  /api/v1/collections/{name}` – view collection details
- `DELETE /api/v1/collections/{name}` – delete collection
- `GET  /metrics` – Prometheus metrics

## Security
- Set `API_KEY` in `.env` to enable API‑key authentication. Clients must send `Authorization: Bearer <API_KEY>` or `X-API-KEY: <API_KEY>`.
- Rate limiting defaults to **60 requests per minute** (configurable via `.env`).

## Production tips
- Use SSD for `data/qdrant/storage`.
- Enable `QDRANT_API_KEY` and put the service behind a reverse proxy (NGINX/Caddy) when exposing publicly.
- Schedule periodic snapshots of `data/qdrant/snapshots`.
- Keep separate `.env` files for dev and prod.

---
*This README now includes an architecture diagram and a detailed evaluation to help you understand the design and next improvement steps.*



```mermaid
flowchart TB
    subgraph clients [Clients]
        Gradio[Gradio UI :7860]
        API[REST clients]
    end

    subgraph gateway [Gateway :8080]
        GW[api/v1/chat, rag/*, agent/*]
    end

    subgraph services [Microservices]
        RAG[RAG Service :8001]
        Agent[Agent Service :8002]
    end

    subgraph infra [Infrastructure]
        Qdrant[(Qdrant :6333)]
        Redis[(Redis :6379)]
        Ollama[Ollama :11434]
        SQLite[(SQLite ./data/agent/)]
    end

    API --> GW
    Gradio --> RAG
    GW --> RAG
    GW --> Agent
    Agent -->|search_tool HTTP| RAG
    RAG --> Qdrant
    RAG --> Redis
    Agent --> Ollama
    Agent --> SQLite
```

---

## Từng layer

### 1. RAG Service (`:8001`) — **Ổn định nhất**
- Hybrid search: dense + sparse + rerank (Qdrant)
- Ingest: text, file, batch, URL
- API: `/api/v1/retrieval`, `/api/v1/ingest`, `/api/v1/collections`
- Middleware: JWT, Redis rate-limit, Prometheus
- Gradio UI vẫn gọi **trực tiếp** RAG (không qua gateway)

### 2. Agent Service (`:8002`) — **Đã có đủ core**
| Module | Trạng thái |
|--------|-----------|
| **Tools** | `search`, `summarize`, `citation` — gọi RAG qua HTTP |
| **Memory** | Short-term (RAM) + Long-term (SQLite) + Vector facts (keyword recall) |
| **Reasoning** | Planning → Execute → Reflection → Revise (nếu cần) |
| **Persistence** | Lưu runs + feedback vào `./data/agent/agent.db` |

**Agent loop hiện tại:**
```
Load memory → Plan → RAG search → Generate → Cite → Reflect → [Revise] → Save run → Ghi memory
```

**API:**
- `POST /api/v1/agent/run` — trả `run_id`, `plan`, `reflections`
- `GET /api/v1/agent/sessions/{id}/history`
- `POST /api/v1/agent/feedback`

### 3. Gateway (`:8080`) — **Proxy + orchestrate**
- `POST /api/v1/chat` — `mode=auto|rag|agent`
- `POST /api/v1/rag/search`, `/rag/ingest`
- `POST /api/v1/agent/run`
- `GET /api/v1/health` — check cả RAG + Agent

### 4. Infrastructure — **Có skeleton deploy**
- `docker-compose.dev.yml` — Qdrant + Redis + RAG + Agent + Gateway + Nginx
- `infrastructure/docker/Dockerfile.{rag,agent,gateway}`
- `infrastructure/kubernetes/{rag,agent,gateway}-service.yaml`

---

## Chạy như thế nào

**Cách 1 — Local từng service:**
```bash
docker compose up -d                    # Qdrant + Redis
qdrant-rag      # :8001
qdrant-agent    # :8002
qdrant-gateway  # :8080
```

**Cách 2 — Full stack Docker:**
```bash
docker compose -f docker-compose.dev.yml up --build
```

**Cách 3 — Gradio (monolith, không qua gateway):**
```bash
qdrant-gradio
```

---

## Chưa xong / cần lưu ý

| Vấn đề | Mức độ |
|--------|--------|
| `retrieve.py` import sai `src.core.config` → `src.rag_service.core.config` | Bug — RAG API có thể lỗi |
| Auth router (`/token`) chưa mount trong RAG routes | Thiếu |
| `Dockerfile` gốc CMD trỏ `src.app.server` (sai) | Bug deploy |
| Tests outdated (path API cũ) | Thiếu |
| `decision_maker.py`, `tools/rag/*` — file rỗng, chưa dùng | Stub |
| Vector memory dùng keyword, chưa embed qua Qdrant | Đơn giản hóa |
| Gradio chưa nối gateway/agent | Tách biệt |
| Docs (`RAG.md`, `AGENT.md`...) | Chưa có |

---

## Tóm lại

| Thành phần | Maturity |
|-----------|----------|
| Qdrant + ingest/retrieve | Production-ready |
| RAG API | ~80% (có bug import) |
| Agent (memory/reasoning/persistence) | MVP hoạt động được |
| Gateway | MVP proxy + orchestrate |
| Deploy multi-service | Có compose + K8s skeleton |
| E2E test / docs | Chưa |

**Có thể demo flow đầy đủ ngay:** Client → Gateway → Agent (có memory) → RAG → Qdrant → Ollama → trả answer kèm citations + lưu session.

Bước tiếp theo hợp lý nhất là **fix bug import RAG** để 3 service chạy ổn định end-to-end. Bạn muốn làm bước đó không?