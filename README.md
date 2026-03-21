# FastAPI Task Manager API

A production-grade RESTful API for managing daily tasks, built with FastAPI, SQLAlchemy, and JWT authentication.

## Tech Stack

- **Framework**: FastAPI
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Auth**: JWT (python-jose) + bcrypt password hashing
- **Database**: SQLite (development) / PostgreSQL (production)
- **Testing**: pytest + httpx
- **Linting**: ruff
- **Containerization**: Docker + Docker Compose
- **CI/CD**: GitHub Actions

## Project Structure

```
fastapi-task-manager/
├── main.py                  # App entry point, middleware, exception handlers
├── database.py              # SQLAlchemy engine and session management
├── model.py                 # ORM models (User, TaskManager)
├── schema.py                # Pydantic request/response schemas
├── logger.py                # Structured JSON logging
├── readyaml.py              # YAML config reader
├── properties.yaml          # Centralized app configuration
├── requirements.txt         # Python dependencies
├── Dockerfile               # Container image build recipe
├── docker-compose.yml       # Multi-container orchestration
├── ruff.toml                # Linter configuration
├── .env.example             # Environment variable template
├── routers/
│   ├── authentication.py    # Auth endpoints (register, login, activate/deactivate)
│   ├── task.py              # Task CRUD endpoints
│   └── system.py            # Health check and system info
├── services/
│   └── auth_service.py      # Password hashing, JWT, user verification
└── tests/
    ├── conftest.py           # Shared fixtures (test DB, client, auth)
    ├── test_health.py        # Health and system info tests
    ├── test_auth.py          # Authentication tests
    └── test_tasks.py         # Task CRUD tests
```

## API Endpoints

### System
| Method | Endpoint        | Description         | Auth |
|--------|-----------------|---------------------|------|
| GET    | `/health-check` | Health check        | No   |
| GET    | `/sysinfo`      | System information  | No   |

### Authentication
| Method | Endpoint           | Description                  | Auth |
|--------|--------------------|------------------------------|------|
| POST   | `/create-user`     | Register a new user          | No   |
| POST   | `/access-token`    | Login and get JWT token      | No   |
| POST   | `/activate-user`   | Reactivate a deactivated user| No   |
| POST   | `/deactivate-user` | Deactivate a user account    | No   |

### Tasks (all require JWT)
| Method | Endpoint           | Description                              |
|--------|--------------------|------------------------------------------|
| POST   | `/tasks`           | Create a new task                        |
| GET    | `/tasks`           | List tasks (pagination, filter, sort)    |
| GET    | `/tasks/{task_id}` | Get a single task by ID                  |
| PUT    | `/tasks/{task_id}` | Update a task (partial updates supported)|
| DELETE | `/tasks/{task_id}` | Delete a task                            |

**Query parameters for `GET /tasks`:**
- `status` -- Filter by `Pending` or `Completed`
- `page` -- Page number (default: 1)
- `limit` -- Items per page (default: 10)
- `sort_by` -- Sort field (default: `created_at`)
- `order` -- `asc` or `desc` (default: `desc`)

## Getting Started

### Prerequisites
- Python 3.14+
- Docker and Docker Compose (for containerized setup)

### Local Development

```bash
# Clone the repo
git clone https://github.com/subhankardash4474/fastapi-task-manager.git
cd fastapi-task-manager/fastapi-task-manager

# Create and configure environment
cp .env.example .env
# Edit .env and set a real JWT_SECRET_KEY (generate with: python -c "import secrets; print(secrets.token_hex(32))")

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:taskmanager --reload

# Open Swagger docs
# http://localhost:8000/documentation
```

### Docker (Production)

```bash
# Start app + PostgreSQL
docker-compose up --build

# Open Swagger docs
# http://localhost:8000/documentation

# Stop
docker-compose down

# Stop and delete all data
docker-compose down -v
```

## Running Tests

```bash
# Run all tests
py -m pytest tests/ -v

# Run a specific test file
py -m pytest tests/test_auth.py -v

# Run a single test
py -m pytest tests/test_auth.py::test_create_user -v
```

## Linting

```bash
# Check for lint errors
py -m ruff check .

# Auto-fix all fixable errors
py -m ruff check . --fix
```

## CI/CD Pipeline (GitHub Actions)

The project includes a GitHub Actions workflow at `.github/workflows/ci.yml` that runs automatically on every push and pull request to `main`/`master`.

### Pipeline Stages

```
Push / Pull Request
      │
      ▼
┌──────────┐     ┌──────────┐     ┌──────────┐
│  1. Lint  │────▶│  2. Test  │────▶│ 3. Build │
│  (ruff)   │     │ (pytest)  │     │ (Docker)  │
└──────────┘     └──────────┘     └──────────┘
```

Each stage only runs if the previous one passes:

1. **Lint** -- Runs `ruff check .` to catch import ordering issues, unused imports, and style violations
2. **Test** -- Installs dependencies and runs all 21 pytest tests against an in-memory SQLite database
3. **Build** -- Builds the Docker image to verify the Dockerfile is valid

### How to Use

1. Push your code to GitHub:
   ```bash
   git add .
   git commit -m "your changes"
   git push origin master
   ```

2. Go to your GitHub repo and click the **Actions** tab

3. You'll see the CI pipeline running with three stages. Green checkmarks mean everything passed, red X means something failed -- click on it to see the error details.

4. For pull requests, GitHub shows the CI status directly on the PR page and blocks merging if any stage fails.

### Viewing Results

- **GitHub repo** > **Actions** tab > click on the latest workflow run
- Each job (lint, test, build) can be expanded to see detailed logs
- Failed steps show the exact error and line number

## Environment Variables

| Variable             | Description                    | Default       |
|----------------------|--------------------------------|---------------|
| `ENVIRONMENT`        | `Development` or `Production`  | `Development` |
| `JWT_SECRET_KEY`     | Secret key for signing JWTs    | *(required)*  |
| `JWT_ALGORITHM`      | JWT signing algorithm          | `HS256`       |
| `JWT_EXPIRY_MINUTES` | Token expiration in minutes    | `60`          |
| `HASH_ALGORITHM`     | Password hashing algorithm     | `bcrypt`      |
| `databaseUrl`        | PostgreSQL URL (production)    | *(from YAML)* |
| `ALLOWED_ORIGINS`    | CORS allowed origins (production) | `*`        |

## Author

**Subhankar Dash** -- subhankar4474@gmail.com
