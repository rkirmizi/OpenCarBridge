# Supported Vehicles

| Vehicle | Variant | Status |
|---|---|---|
| Mitsubishi Pajero IV | 2015, 3.2 DI-D | Planned |
| Kia Sorento XM | Variant to be confirmed | Planned |

No physical vehicle compatibility has been verified. Request a vehicle using the [Vehicle Support Request](https://github.com/rkirmizi/OpenCarBridge/issues/new?template=vehicle-support.yml).

## Triage
- Configuration only: existing adapter and transport are compatible.
- Adapter extension: independent vehicle protocol implementation.
- Hardware extension: independent transport or electrical interface.
- Core change: exceptional, requires an architecture decision and regression tests.

Keep vehicle profiles, transport, feature plugins and core separate. Each adapter should declare supported capabilities and validation evidence; unknown capabilities default to unavailable. Planned, experimental and verified are distinct states. Verification is per variant and capability, not merely per model. Full VIN is not required.
