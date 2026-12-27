# Supported Vehicles

[Project home](../README.md) | [Türkçe ana sayfa](../README.tr.md)

[Back to project home](../README.md)

## Vehicle guides

- [2015 Mitsubishi Pajero IV](vehicles/pajero-iv.md)
- [2010 Kia Sorento XM](vehicles/sorento-xm.md)

| Vehicle | Variant | Status |
|---|---|---|
| Mitsubishi Pajero IV | 2015, 3.2 DI-D | Planned |
| Kia Sorento XM | 2010, engine to be confirmed | Planned |

No physical vehicle compatibility has been verified. Request a vehicle using the [Vehicle Support Request](https://github.com/rkirmizi/OpenCarBridge/issues/new?template=vehicle-support.yml).

## Triage
- Configuration only: existing adapter and transport are compatible.
- Adapter extension: independent vehicle protocol implementation.
- Hardware extension: independent transport or electrical interface.
- Core change: exceptional, requires an architecture decision and regression tests.

Keep vehicle profiles, transport, feature plugins and core separate. Each adapter should declare supported capabilities and validation evidence; unknown capabilities default to unavailable. Planned, experimental and verified are distinct states. Verification is per variant and capability, not merely per model. Full VIN is not required.
