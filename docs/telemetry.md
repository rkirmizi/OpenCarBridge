# Vehicle telemetry and alerts

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

Planned capability catalog: fuel level and range, individual tire pressures, battery voltage, coolant temperature, odometer, ambient temperature, atmospheric pressure, altitude, doors, windows, locks, lights, HVAC and OEM warnings. Every capability is independently validated per vehicle variant. Unsupported values are unavailable, never zero. Display observation time and derive freshness per metric; parked sensors may sleep. Distinguish OEM warnings from configurable thresholds. Fuel threshold is user-configurable; use hysteresis and deduplication. Preserve OEM warning semantics and do not clear diagnostic codes. History and push notifications require consent and access control. Synthetic readings must be explicitly labeled.
