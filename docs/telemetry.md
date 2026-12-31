# Vehicle telemetry and alerts

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Capability evidence is recorded independently per reference profile revision.
Unsupported or unvalidated values are unavailable, never zero. Telemetry history
preserves observation time and quality; the profile capability catalog can
provide a freshness interval. Parked sensors may sleep, so stale values must not
be presented as current.

The threshold evaluator emits only state transitions and uses configurable
hysteresis; unavailable readings do not clear an active alert. OEM warnings
remain separate signals and retain their OEM source/severity. This prototype
does not persist user threshold preferences or send push notifications.
Synthetic readings must be explicitly labeled.
