# Backend

Proposed Python/FastAPI service for authenticated users and devices, telemetry, alerts and command lifecycle. No direct remote CAN access. Commands require authorization, expiry, replay protection and local safety checks.

## Local synthetic API

Run `docker compose up --build api`, then open http://localhost:8000/docs. Endpoints: `/health` and `/v1/demo/telemetry`. This is a local demo only; no authentication, device ingestion, real telemetry or remote commands. The demo response uses the version 1 telemetry envelope with synthetic source, observation timestamp and quality. Full schema validation and production ingestion remain pending. Stop with `docker compose down`.
