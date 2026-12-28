# Contracts

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Versioned capability, telemetry, alert and command schemas. Telemetry includes source, unit, observation timestamp and freshness. Distinguish OEM warnings from application thresholds.

## Compatibility policy

Version 1 is strict: unknown fields and versions are rejected. Breaking changes require a new version and migration plan; retain old schemas while supported. Valid readings must carry a non-null value; unavailable or invalid readings must carry null rather than fabricated zero. Zero and false remain valid readings. This tightens the pre-release v1 draft; producers must normalize missing or invalid readings before validation. Fixtures are synthetic and do not establish vehicle support. CI runs schema and fixture validation through pytest, including date-time format checks.
