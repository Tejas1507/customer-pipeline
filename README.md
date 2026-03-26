# Customer Data Pipeline

A 3-service Docker pipeline: Flask mock server → FastAPI ingestion → PostgreSQL.

## Prerequisites
- Docker Desktop (running)
- Python 3.11+

## Quick Start

```bash
# 1. Start all services
docker-compose up --build

# 2. Ingest data (run once services are up)
curl -X POST http://localhost:8000/api/ingest

# 3. Query customers from FastAPI
curl http://localhost:8000/api/customers?page=1&limit=5

# 4. Get single customer
curl http://localhost:8000/api/customers/CUST-001

# 5. Query Flask directly
curl http://localhost:5000/api/customers?page=1&limit=5
```

## Services

| Service | Port | Description |
|---|---|---|
| Flask Mock Server | 5000 | Serves customer JSON data |
| FastAPI Pipeline | 8000 | Ingests & queries customer data |
| PostgreSQL | 5432 | Persistent data storage |

## Project Structure

```
customer-pipeline/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── Dockerfile
    └── requirements.txt
```