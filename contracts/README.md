# Contracts

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Versioned capability, telemetry, alert and command schemas. Telemetry includes source, unit, observation timestamp and freshness. Distinguish OEM warnings from application thresholds.

## Compatibility policy

Version 1 is strict: unknown fields and versions are rejected. Breaking changes require a new version and migration plan; retain old schemas while supported. Unavailable or invalid readings should carry null rather than fabricated zero. Fixtures are synthetic and do not establish vehicle support. CI runs schema and fixture validation through pytest, including date-time format checks.
