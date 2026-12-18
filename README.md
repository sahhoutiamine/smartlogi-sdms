# SmartLogi SDMS

Smart Delivery Management System for parcel tracking, courier assignment and delivery lifecycle management in Morocco, with an intelligent customer-support chatbot powered by a fine-tuned large language model.

## Project overview

SmartLogi is a REST API for an e-commerce delivery business. It manages shippers, recipients, couriers, delivery zones, parcels and delivery history. It also integrates a customer-support chatbot using the trained model from the Smart Support AI project.

The API uses a feature-based modular monolith with a lightweight Clean Architecture. Business logic remains in the service layer, while data access is handled by repositories. The chatbot is isolated from the logistics modules and communicates with its inference engine through HTTP.

## Features

- Manage shippers, recipients, delivery zones and couriers.
- Create parcels and generate unique tracking numbers.
- Assign available couriers who belong to the parcel's delivery zone.
- Manage parcel status transitions from creation to delivery.
- Record delivery history automatically when a parcel is created or its status changes.
- Require proof of delivery before completing a delivery.
- Search, filter, sort and paginate logistics records.
- Track parcels through their tracking numbers.
- Provide general customer support through a fine-tuned LLM.
- Support conversational history in chatbot requests.
- Validate API requests with Pydantic and handle errors consistently.
- Monitor API latency, HTTP status codes and request identifiers.

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3.11 |
| REST API | FastAPI |
| Data validation | Pydantic 2 |
| ORM | SQLAlchemy 2 |
| Database | PostgreSQL 17 |
| Migrations | Alembic |
| Configuration | pydantic-settings, environment variables |
| Logging | Python logging |
| LLM | Fine-tuned Qwen2.5-1.5B-Instruct |
| Model serving | vLLM CPU (0.35.0+cpu tested) |
| HTTP client | httpx |
| Tests | Pytest |
| Interactive API documentation | Swagger / OpenAPI |
| Containers | Docker and Docker Compose |
| Project management | Jira Kanban |
| Version control | Git and GitHub |

## Architecture

```mermaid
flowchart TD
    U["Client / Swagger"] --> API["FastAPI"]
    API --> LR["Logistics routers"]
    LR --> LS["Services"]
    LS --> R["Repositories"]
    R --> DB[("PostgreSQL")]
    API --> CR["Chatbot router"]
    CR --> CS["Chatbot service"]
    CS --> HC["httpx client"]
    HC --> V["vLLM REST API"]
    V --> M["Fine-tuned Qwen2.5-1.5B"]
```

### Separation of responsibilities

| Layer | Responsibility |
| --- | --- |
| Router | Exposes HTTP endpoints and delegates requests |
| Service | Implements business rules and orchestrates operations |
| Repository | Reads and writes database records |
| Model | Defines SQLAlchemy entities and relationships |
| Schema | Validates and serializes data with Pydantic |
| Mapper | Converts between database entities and API representations |
| Chatbot client | Communicates with vLLM using HTTP |
| Core | Configuration, database, exceptions, logging and middleware |
| Shared | Reusable repository, service, pagination and validation utilities |

## Project structure

Main files and directories (abridged):

```text
smartlogi-sdms/
├── app/
│   ├── main.py
│   ├── api.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── exceptions.py
│   │   ├── exception_handlers.py
│   │   ├── logging.py
│   │   ├── middleware.py
│   │   └── models.py
│   ├── modules/
│   │   ├── client_expediteur/
│   │   ├── destinataire/
│   │   ├── zone/
│   │   ├── livreur/
│   │   ├── colis/
│   │   ├── historique_livraison/
│   │   └── chatbot/
│   │       ├── client.py
│   │       ├── schemas.py
│   │       ├── service.py
│   │       └── router.py
│   └── shared/
│       ├── base_repository.py
│       ├── base_service.py
│       ├── pagination.py
│       └── validators.py
├── alembic/
│   └── versions/
├── tests/
│   ├── conftest.py
│   ├── integration/
│   └── unit/
├── alembic.ini
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

Each logistics module contains its own models, schemas, mapper, repository, service and router where applicable. The chatbot has no database repository because it calls a separate inference API.

## Data model

The database contains six business tables.

| Table | Description |
| --- | --- |
| `client_expediteur` | Sender information |
| `destinataire` | Recipient information |
| `zone` | Geographic delivery zones |
| `livreur` | Couriers and their assigned zones |
| `colis` | Parcels, tracking, assignment and delivery status |
| `historique_livraison` | Parcel creation and status-change history |

```mermaid
erDiagram
    CLIENT_EXPEDITEUR ||--o{ COLIS : sends
    DESTINATAIRE ||--o{ COLIS : receives
    ZONE ||--o{ LIVREUR : contains
    ZONE ||--o{ COLIS : serves
    LIVREUR o|--o{ COLIS : assigned_to
    COLIS ||--o{ HISTORIQUE_LIVRAISON : records
```

This diagram summarizes the relationships; the SQLAlchemy models and Alembic migrations are the source of truth for columns and constraints.

## Business rules

- Every parcel receives a unique tracking number.
- Creating a parcel automatically creates its first history entry.
- Every status change automatically creates a history entry.
- Status transitions must respect the permitted delivery lifecycle.
- A courier must be available and belong to the parcel's zone before assignment.
- A parcel cannot be delivered without an assigned courier and proof of delivery.
- Parcel updates and associated history records must remain consistent through database transactions.

### Delivery lifecycle

```mermaid
flowchart LR
    A[Creation] --> B[Collection]
    B --> C[Storage]
    C --> D[Transit]
    D --> E[Delivery]
```

These are conceptual English labels. Use the actual `StatutColis` enum documented in Swagger when submitting status updates. Cancellation and permitted transitions are enforced by the service layer.

## Installation and local deployment

### Prerequisites

- Git
- Docker Desktop running Linux containers
- Docker Compose
- A compatible CPU and sufficient RAM for local vLLM inference
- The exported, merged Hugging Face model from the Smart Support AI project

The tested local machine used Windows, WSL2 through Docker Desktop, an Intel Core i5-1235U (AVX2), approximately 16 GB of system RAM, and a 7.6 GiB Docker memory capacity. No GPU or separate Ubuntu distribution was required for this CPU deployment.

### 1. Obtain the project

Clone your SmartLogi GitHub repository, replacing the URL below with its actual URL, or enter your existing local checkout:

```powershell
git clone <your-smartlogi-repository-url>
cd smartlogi-sdms
```

### 2. Prepare the trained model

SmartLogi does not retrain the model. Place the final exported model in the sibling Smart Support AI project:

```text
workspace/
├── smart-support-ai/
│   └── models/
│       └── final/
│           ├── config.json
│           ├── generation_config.json
│           ├── model.safetensors
│           ├── tokenizer.json
│           ├── tokenizer_config.json
│           └── chat_template.jinja
└── smartlogi-sdms/
    └── docker-compose.yml
```

The vLLM service mounts `../smart-support-ai/models/final` at `/model` in read-only mode. If your model is stored somewhere else, update the source path in the Compose volume configuration. Do not change the weights or commit the model files to this repository.

### 3. Configure environment variables

From the SmartLogi directory, copy the example configuration if you do not already have a local configuration:

```powershell
Copy-Item .env.example .env
```

Example development settings (replace the database password with your own value and keep the database service configuration consistent):

```dotenv
APP_NAME="SmartLogi SDMS"
APP_VERSION=1.0.0
APP_ENV=development
DEBUG=False
API_V1_PREFIX=/api/v1

POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_DB=smartlogi
POSTGRES_USER=smartlogi_user
POSTGRES_PASSWORD=replace_with_your_password

LLM_BASE_URL=http://vllm:8000/v1
LLM_MODEL_NAME=support-llm
LLM_API_KEY=
LLM_TIMEOUT=180

LOG_LEVEL=INFO
```

Keep `.env` private. Commit only `.env.example` with placeholder credentials.

### 4. Start the containers

```powershell
docker compose config --services
docker compose up -d --build
docker compose ps
```

The three services are `api`, `db` and `vllm`.

Wait for vLLM to finish loading:

```powershell
docker compose logs -f vllm
```

Press Ctrl+C after `Application startup complete`. This exits log following without stopping the detached containers.

### 5. Apply the database migrations

```powershell
docker compose exec api alembic upgrade head
docker compose exec api alembic current
docker compose exec api alembic check
```

A synchronized database should report `No new upgrade operations detected.` when checked.

### 6. Open the API documentation

| Service | Address |
| --- | --- |
| SmartLogi Swagger | http://localhost:8000/docs |
| SmartLogi OpenAPI schema | http://localhost:8000/openapi.json |
| SmartLogi health | http://localhost:8000/health |
| Chatbot health | http://localhost:8000/api/v1/chatbot/health |
| vLLM Swagger | http://localhost:8001/docs |
| vLLM model list | http://localhost:8001/v1/models |

The FastAPI and vLLM containers must share the Compose network `smartlogi-network`. Inside FastAPI, use `http://vllm:8000/v1`, not `localhost:8001`. Port 8001 is the host-side published port.

## REST API reference

All business endpoints use the prefix `/api/v1`. Swagger contains the exact request schemas, enum values and supported query parameters.

| Module | Method | Path |
| --- | --- | --- |
| Shippers | POST, GET | `/clients-expediteurs` |
| Shippers | GET, PATCH, DELETE | `/clients-expediteurs/{client_id}` |
| Recipients | POST, GET | `/destinataires` |
| Recipients | PATCH, DELETE | `/destinataires/{destinataire_id}` |
| Zones | POST, GET | `/zones` |
| Zones | GET | `/zones/active` |
| Zones | GET | `/zones/ville/{ville}` |
| Zones | GET, PATCH, DELETE | `/zones/{zone_id}` |
| Couriers | POST, GET | `/livreurs` |
| Couriers | GET | `/livreurs/zone/{zone_id}` |
| Couriers | GET | `/livreurs/zone/{zone_id}/available` |
| Couriers | GET, PATCH, DELETE | `/livreurs/{livreur_id}` |
| Parcels | POST, GET | `/colis` |
| Parcels | GET | `/colis/tracking/{numero_suivi}` |
| Parcels | POST | `/colis/proofs` |
| Parcels | GET, PATCH | `/colis/{colis_id}` |
| Parcels | PATCH | `/colis/{colis_id}/assign` |
| Parcels | PATCH | `/colis/{colis_id}/status` |
| Parcels | GET | `/colis/{colis_id}/history` |
| History | GET | `/historique-livraison/colis/{colis_id}` |
| History | GET | `/historique-livraison/colis/{colis_id}/latest` |
| Chatbot | POST | `/chatbot/chat` |
| Chatbot | GET | `/chatbot/health` |

System endpoints: `GET /` and `GET /health` (without the version prefix).

Example parcel list request:

```http
GET /api/v1/colis?page=1&page_size=10&sort_by=date_creation&sort_order=desc
```

Use Swagger to discover the supported search fields, filters and sorting choices for each module.

## Intelligent customer-support chatbot

### Model origin

The model comes from the earlier Smart Support AI project:

- Base model: [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).
- Dataset: [Bitext Customer Support LLM Chatbot Training Dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset).
- The earlier project experimented with LoRA and QLoRA fine-tuning and model evaluation.
- The final exported model is reused here for inference; SmartLogi does not fine-tune or evaluate all three model variants again.

### CPU inference configuration

| Parameter | Tested configuration |
| --- | --- |
| Docker image | `vllm/vllm-openai-cpu:latest-x86_64` |
| Installed vLLM version | 0.35.0+cpu |
| Served model name | `support-llm` |
| Model directory | `/model` |
| Precision | BF16 |
| Maximum model context | 1024 tokens |
| Maximum simultaneous sequences | 1 |
| KV cache | 128 MiB |
| Execution mode | Eager |
| Chatbot maximum output | 128 tokens |
| HTTP timeout | 180 seconds |

This configuration was selected for a CPU-only laptop with limited Docker memory. The CPU backend used a PyTorch linear fallback for operations that could not use oneDNN. It is functional for local, limited-concurrency testing, not a throughput-optimized production deployment. The moving image tag should be pinned to a verified version or digest for reproducible deployments.

### Chatbot request

```http
POST /api/v1/chatbot/chat
Content-Type: application/json
```

```json
{
  "message": "How can I track my parcel?",
  "history": []
}
```

Example response format:

```json
{
  "reply": "Use your parcel tracking number in the tracking feature.",
  "model": "support-llm"
}
```

The response text above is illustrative; generated text varies.

To include conversation history:

```json
{
  "message": "Where can I find it?",
  "history": [
    {
      "role": "user",
      "content": "How can I track my parcel?"
    },
    {
      "role": "assistant",
      "content": "You need your tracking number."
    }
  ]
}
```

The API validates the message and history, adds a SmartLogi system prompt in the service layer, calls vLLM through httpx and returns the generated response. History is provided by the caller; this module does not persist chat sessions.

The chatbot provides general guidance. Live tracking information must be retrieved through the dedicated parcel tracking endpoint, not invented by the model.

## Error handling and monitoring

Custom application exceptions and global exception handlers centralize errors. Representative HTTP status codes include:

| Status | Meaning |
| --- | --- |
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful deletion |
| 404 | Resource not found |
| 409 | Conflict |
| 422 | Validation failure or business rule violation |
| 500 | Unexpected server error |
| 502 | Invalid LLM response |
| 503 | LLM unavailable |
| 504 | LLM request timed out |

Middleware adds an `X-Request-ID` header and logs the request method, route template, status code and duration for handled requests.

Example log format:

```text
2026-12-18 15:28:41,160 | INFO | smartlogi.requests | GET /health | status=200 | duration=75.89ms | request_id=...
```

Inspect the running services:

```powershell
docker compose ps
docker compose logs --tail=30 api
docker compose logs --tail=30 vllm
docker stats --no-stream
```

During local testing, the three containers used approximately 5.77 GiB of memory in total at one recorded snapshot, including about 5.635 GiB for vLLM. Memory and generation speed vary with requests and system load.

## Testing

The project includes unit and integration tests for validation, repositories, business rules, API endpoints, pagination, chatbot behavior and monitoring.

Run all tests:

```powershell
docker compose exec api python -m pytest -v
```

Run the complete parcel lifecycle test:

```powershell
docker compose exec api python -m pytest tests/integration/test_api.py::test_complete_parcel_lifecycle -v
```

Run only the chatbot integration tests:

```powershell
docker compose exec api python -m pytest tests/integration/test_chatbot.py -v
```

Run monitoring tests:

```powershell
docker compose exec api python -m pytest tests/unit/test_monitoring.py -v
```

### Verified test results

| Test group | Passed |
| --- | ---: |
| Schemas | 11 |
| Repositories | 13 |
| Services | 15 |
| REST API | 8 |
| Pagination and filtering | 10 |
| Chatbot | 9 |
| Monitoring | 4 |
| **Total** | **70** |

Final recorded run: **70 passed, 1 warning in 5.55 seconds**. The remaining test-suite warning is a dependency deprecation warning; the duplicate Swagger operation warning was corrected. Alembic also reported no new upgrade operations.

Automated chatbot integration tests mock the inference service: they validate transport, message preparation and error handling, not the factual quality of model responses. Real response generation and conversation history were also checked manually through Swagger.

## Demonstration scenario

1. Create a delivery zone.
2. Create a sender and recipient.
3. Create an available courier assigned to that zone.
4. Create a parcel and verify its first delivery-history entry.
5. Assign the correct courier and demonstrate rejection of an invalid assignment.
6. Move the parcel through its permitted delivery statuses.
7. Upload valid proof of delivery through the proof endpoint.
8. Complete delivery and inspect the tracking result and history.
9. Demonstrate filtering or pagination in the parcel list.
10. Send a question to the chatbot, then a follow-up with conversation history.
11. Inspect logs and the request ID to explain application monitoring.

## Project management

Development follows a Jira Kanban workflow: Backlog, To Do, In Progress, Review/Testing and Done (use the actual board column names configured for the project). Work progressed through project initialization, data modeling, repositories, services, REST endpoints, chatbot integration, observability and final validation. Git commits separate features and fixes.

## Stop and troubleshoot

Stop services while preserving database volumes:

```powershell
docker compose stop
```

Start them again:

```powershell
docker compose up -d
```

Do not use `docker compose down -v` unless you intentionally want to remove the project's volumes and stored database data.

| Symptom | Check |
| --- | --- |
| Docker API connection error | Start Docker Desktop and verify the Linux engine is running |
| vLLM cannot find the model | Verify the mounted sibling model directory and files |
| FastAPI cannot resolve `vllm` | Verify both services share the same Compose network |
| Chatbot returns 503 | Inspect vLLM status, logs and model availability |
| Chatbot returns 504 | Check generation duration and configured LLM timeout |
| Chatbot returns 422 | Check message validation and the total 1024-token context |
| Container exits under memory pressure | Inspect Docker memory usage and reduce workload or increase available memory safely |
| Swagger is unavailable | Inspect FastAPI logs for import or configuration errors |
| Schema changes are needed | Review models and use Alembic migrations |

## Current limitations and future work

- The chatbot is not connected to live parcel records or company knowledge-base tools.
- Fine-tuning does not eliminate hallucinations or invented procedures; model answers should not be treated as verified tracking information.
- CPU inference has limited concurrency and may be slow. Context length is capped to suit the tested machine.
- Chat history is supplied in requests, rather than stored by the chatbot.
- The project is a REST API with Swagger for interaction and testing; a dedicated frontend is a possible extension.
- Before production use, assess authentication and authorization, secret management, personal-data protection, rate limiting, secure proof-file handling and deployment hardening.
- Current monitoring uses logs and health checks; production metrics, alerting and tracing can be added later.
- Larger-scale load tests and formal human evaluation of the SmartLogi chatbot remain future validation work.

## Author

Individual software and AI development project — SmartLogi SDMS.
