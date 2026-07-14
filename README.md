# API Automation Framework

Enterprise-grade REST API test automation built with **Python**, **Pytest**, and **Requests**.  
Designed for SDET / QA Automation portfolios, GitHub showcases, and technical interviews.

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![Pytest](https://img.shields.io/badge/Pytest-8.x-green)
![Requests](https://img.shields.io/badge/HTTP-Requests-orange)
![Allure](https://img.shields.io/badge/Reporting-Allure%20%7C%20HTML-purple)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-black)
![Status](https://img.shields.io/badge/Tests-34%20passed-brightgreen)

---

## Project Overview

**API-Automation-Framework** is a production-style API automation suite that validates [DummyJSON](https://dummyjson.com) endpoints using industry patterns found in large engineering organizations.

It demonstrates:

- Layered architecture (tests → API clients → HTTP base client → utilities)
- Reusable session management with retries, timeouts, and Bearer token auth
- Data-driven testing plus dynamic Faker payloads
- JSON Schema contract validation
- Structured request/response logging
- HTML and Allure reporting
- Parallel execution and GitHub Actions CI

**Test API:** `https://dummyjson.com`  
**Latest local run:** **34 / 34 passed (100%)**

---

## Features

| Capability | Description |
|------------|-------------|
| Base API Client | Shared `requests.Session`, retries, timeouts, SSL toggle |
| Auth & Bearer Tokens | Login flow with automatic token injection |
| Generic HTTP Verbs | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |
| Resource Clients | Auth, Users, Products, Orders (Carts) |
| Request / Response Logging | Timestamped logs under `logs/` |
| JSON Schema Validation | Contract checks via `jsonschema` |
| Custom Assertions | Status, body, schema, response-time helpers |
| Data-Driven Tests | Static JSON under `testdata/` |
| Faker Test Data | Dynamic create payloads |
| Performance Checks | Response time threshold (default &lt; 2s) |
| Markers | `smoke`, `regression`, `auth`, `users`, `products`, `orders`, `negative`, `schema`, `performance` |
| Parallel Runs | `pytest-xdist` (`-n auto`) |
| Flaky Retries | `pytest-rerunfailures` |
| Reports | pytest-html + Allure |
| CI/CD | GitHub Actions with artifact upload |

---

## Folder Structure

```text
API-Automation-Framework/
│
├── api/                          # HTTP resource clients
│   ├── base_api.py               # Session, auth, retry, logging, verbs
│   ├── auth_api.py               # POST /auth/login + token handling
│   ├── users_api.py              # Users CRUD
│   ├── products_api.py           # Products CRUD
│   └── orders_api.py             # Carts (orders analogue)
│
├── tests/                        # Test suites
│   ├── smoke/                    # Critical-path smoke tests
│   ├── regression/               # Cross-cutting negative / schema / perf
│   ├── auth/
│   ├── users/
│   ├── products/
│   └── orders/
│
├── schemas/                      # JSON Schema contracts
│   ├── user_schema.json
│   ├── product_schema.json
│   └── order_schema.json
│
├── testdata/                     # Static data-driven fixtures
│   ├── login.json
│   ├── users.json
│   └── products.json
│
├── utils/                        # Shared helpers
│   ├── logger.py
│   ├── config.py
│   ├── faker_data.py
│   ├── json_reader.py
│   ├── schema_validator.py
│   └── assertions.py
│
├── config/
│   └── settings.py               # Env-backed configuration
│
├── reports/                      # HTML + Allure outputs
├── logs/                         # Request/response logs
├── docs/screenshots/             # Sample report images
│
├── .github/workflows/
│   └── api-tests.yml             # CI pipeline
│
├── conftest.py                   # Fixtures & hooks
├── pytest.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Architecture Diagram

```text
┌────────────────────────────────────────────────────────────────┐
│                         TEST LAYER                             │
│   smoke │ regression │ auth │ users │ products │ orders        │
└───────────────────────────────┬────────────────────────────────┘
                                │ fixtures (conftest.py)
┌───────────────────────────────▼────────────────────────────────┐
│                       API CLIENT LAYER                         │
│          AuthApi │ UsersApi │ ProductsApi │ OrdersApi          │
└───────────────────────────────┬────────────────────────────────┘
                                │ extends
┌───────────────────────────────▼────────────────────────────────┐
│                      BaseApiClient                             │
│   Session │ Retry │ Timeout │ Bearer Auth │ Logging │ Allure   │
└───────────────────────────────┬────────────────────────────────┘
                                │ uses
┌───────────────────────────────▼────────────────────────────────┐
│  utils/  logger · faker · schema · assertions · json_reader    │
│  config/ settings.py   │  schemas/  │  testdata/               │
└───────────────────────────────┬────────────────────────────────┘
                                │ HTTP
┌───────────────────────────────▼────────────────────────────────┐
│                   DummyJSON (https://dummyjson.com)            │
└────────────────────────────────────────────────────────────────┘
```

**Flow:** Tests request fixtures → resource clients call `BaseApiClient` → requests are logged, retried, and attached to Allure → responses are asserted (status, body, schema, time).

---

## Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python 3.12+ |
| Test Runner | Pytest |
| HTTP Client | Requests |
| Schema Validation | jsonschema |
| Test Data | Faker, JSON fixtures |
| Config | python-dotenv |
| Reporting | Allure, pytest-html |
| Parallelism | pytest-xdist |
| Stability | pytest-rerunfailures, pytest-timeout |
| CI/CD | GitHub Actions |

---

## Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd API-Automation-Framework

# 2. Create and activate a virtual environment (Python 3.12+)
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
```

### Optional — Allure CLI (for interactive Allure UI)

```bash
# macOS
brew install allure

# Docs: https://docs.qameta.io/allure/
```

---

## Running Tests

Run the **full suite**:

```bash
pytest
```

Verbose output:

```bash
pytest -v
```

Useful domain filters:

```bash
pytest -m auth
pytest -m users
pytest -m products
pytest -m orders
pytest -m negative
pytest -m performance
pytest -m schema
```

Retries for intermittent network flakes:

```bash
pytest --reruns 2 --reruns-delay 1
```

---

## Running Smoke Suite

Fast critical-path checks (login + list endpoints):

```bash
pytest -m smoke -v
```

Expected: **8 selected** smoke tests.

---

## Running Regression Suite

Broader functional + negative + schema coverage:

```bash
pytest -m regression -v
```

Expected: **30 selected** regression-marked tests.

---

## Running Parallel Tests

Auto-detect worker count:

```bash
pytest -n auto
```

Fixed workers + smoke only:

```bash
pytest -n 4 -m smoke
```

Full suite with retries in parallel (CI-style):

```bash
pytest -n auto --reruns 1 --reruns-delay 1
```

---

## Sample Reports

### pytest-html

Generated automatically on every run (`pytest.ini`):

```bash
open reports/html/report.html
```

Timestamped report:

```bash
STAMP=$(date +%Y%m%d_%H%M%S)
pytest --html=reports/html/report_${STAMP}.html --self-contained-html
```

### Allure

```bash
pytest --alluredir=reports/allure-results
allure serve reports/allure-results

# Static HTML export
allure generate reports/allure-results -o reports/allure-report --clean
```

### Allure Overview (sample)

![Allure Report — 34 tests, 100% passed](docs/screenshots/allure-overview.png)

### Request / Response Logs

```bash
# Latest consolidated log
cat logs/latest.log
```

---

## CI/CD

Workflow file: [`.github/workflows/api-tests.yml`](.github/workflows/api-tests.yml)

| Step | Action |
|------|--------|
| 1 | Checkout repository |
| 2 | Setup Python 3.12 |
| 3 | Install dependencies from `requirements.txt` |
| 4 | Create `.env` from `.env.example` |
| 5 | Run full suite (`pytest -n auto` + reruns) |
| 6 | Generate Allure HTML report |
| 7 | Upload HTML, Allure, and log artifacts |

**Triggers:** push / pull request to `main`, `master`, or `develop`, plus manual `workflow_dispatch`.

**Artifacts retained:** HTML reports (14 days), Allure report (14 days), logs (7 days).

---

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `BASE_URL` | `https://dummyjson.com` | API host |
| `ENVIRONMENT` | `qa` | Environment label |
| `REQUEST_TIMEOUT` | `30` | HTTP timeout (seconds) |
| `MAX_RETRIES` | `3` | Transient failure retries |
| `AUTH_USERNAME` / `AUTH_PASSWORD` | DummyJSON demo user | Login credentials |
| `RESPONSE_TIME_THRESHOLD` | `2.0` | Perf assertion (seconds) |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

---

## Future Enhancements

- [ ] Local API stubbing (WireMock / MockServer) for offline runs
- [ ] OpenAPI / Schemathesis contract fuzzing
- [ ] Slack or Teams notifications on CI failure
- [ ] Static analysis & type checks (`ruff`, `mypy`)
- [ ] Historical Allure trend storage
- [ ] OAuth2 / refresh-token flows for secured APIs
- [ ] Performance baseline trending dashboards

---

## License

MIT — free to use for learning, interviews, and portfolio demos.
# API-Automation-Framework
