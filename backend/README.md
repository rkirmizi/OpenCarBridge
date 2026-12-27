# Backend

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Proposed Python/FastAPI service for authenticated users and devices, telemetry, alerts and command lifecycle. No direct remote CAN access. Commands require authorization, expiry, replay protection and local safety checks.

## Local synthetic API

Run `docker compose up --build api`, then open http://localhost:8000/docs. Endpoints: `/health` and `/v1/demo/telemetry`. This is a local demo only; no authentication, device ingestion, real telemetry or remote commands. The demo response uses the version 1 telemetry envelope with synthetic source, observation timestamp and quality. Full schema validation and production ingestion remain pending. Stop with `docker compose down`.

## Device identity prototype

`GET /v1/device/identity` requires a Bearer token. Configure `OCB_DEVICE_ID` and `OCB_DEVICE_TOKEN_SHA256` in the API process environment. Use a randomly generated high-entropy token; never commit credentials. Missing configuration fails closed. This is a single-device loopback prototype, not production authentication. TLS, provisioning, rotation, revocation, replay protection and per-vehicle authorization remain required before remote deployment.

## Vehicle registry POC

The in-memory registry separates vehicle instances from device identities and rejects duplicate registrations, unknown vehicle bindings and device reassignment. It is a domain component only, not exposed through an API yet. PostgreSQL persistence, ownership authorization and authenticated provisioning remain pending. Advanced fingerprint matching is deferred under #26.
