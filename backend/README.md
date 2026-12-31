# Backend

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Proposed Python/FastAPI service for authenticated users and devices, telemetry, alerts and command lifecycle. No direct remote CAN access. Commands require authorization, expiry, replay protection and local safety checks.

## Local API

Run `docker compose up --build api`, then open http://localhost:8000/docs. The local Compose service is development-only HTTP, bound to host loopback. It provides synthetic demo telemetry, authenticated device ingestion, user identity, and authorized telemetry history. It never exposes raw CAN or live vehicle control. Stop with `docker compose down`.

## Device and user identities

`GET /v1/device/identity` and `POST /v1/device/telemetry` require the configured device Bearer token. Device credentials and the vehicle assignment use `OCB_DEVICE_ID`, `OCB_DEVICE_TOKEN_SHA256`, and `OCB_DEVICE_VEHICLE_ID`.

`GET /v1/user/identity` and `GET /v1/user/vehicles/{vehicle_id}/telemetry` require a user Bearer token. Configure `OCB_USER_CREDENTIALS_JSON` as a JSON array of `{user_id, token_sha256, vehicle_ids}` records. Only the listed vehicles are authorized. Store only SHA-256 hashes of randomly generated high-entropy tokens; missing or invalid configuration fails closed.

History reads are metric-filtered and capped at 100 records per page. Keyset cursors avoid unbounded result sets. Ingestion requires a UUID `Idempotency-Key`; duplicate keys are rejected per device.

## TLS and operational limits

The local Compose API uses HTTP only on loopback. The supported production launcher, `python -m opencarbridge.server`, requires both `OCB_TLS_CERTFILE` and `OCB_TLS_KEYFILE`; forwarded-protocol headers are not trusted. Do not expose the development service remotely. User provisioning, token rotation/revocation, and production identity management still require a dedicated operational design.

The in-memory vehicle registry remains a domain POC. Advanced fingerprint matching is deferred under #26.

## Threshold and profile review foundations

Authenticated users can persist and evaluate hysteretic threshold policies under
`/v1/user/vehicles/{vehicle_id}/thresholds`. Values remain user-owned and
separate from OEM warnings.

`OCB_ADMIN_CREDENTIALS_JSON` enables authenticated profile submission and review
endpoints. Submissions have `submitted`, `approved` or `rejected` state and must
not be interpreted as validated until independently evidenced. This is an
operational review foundation, not an approval of vehicle actuation.

## Example: synthetic ingestion

```sh
curl --fail-with-body \
  -H 'Authorization: Bearer <device-token>' \
  -H 'Idempotency-Key: 018f00b9-9c1f-7b3a-b0ad-7e6a6e4e0001' \
  -H 'Content-Type: application/json' \
  -d '{"vehicle_id":"demo","metrics":[],"alerts":[]}' \
  http://127.0.0.1:8000/v1/device/telemetry
```

Use a unique UUID for `Idempotency-Key` on each event. Repeating the same key
for the same device tests duplicate rejection. The interactive contract and
exact response schema are available at `http://127.0.0.1:8000/docs`.
