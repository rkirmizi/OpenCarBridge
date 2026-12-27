# 2010 Kia Sorento XM

![Reference vehicle](https://commons.wikimedia.org/wiki/Special:FilePath/Kia_Sorento_2.2_CRDi_4WD_Vision_Schwarz.JPG?width=960)

Reference photograph: [Thomas doerfer](https://commons.wikimedia.org/wiki/File:Kia_Sorento_2.2_CRDi_4WD_Vision_Schwarz.JPG), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). External image pending local media import.


**Planned — not verified on a physical vehicle.**

Imagine adding modern comfort to your existing vehicle without replacing its original controls.

## What it could do

| Everyday scenario | Planned feature |
|---|---|
| Leaving the vehicle | Window and mirror automation after safety validation |
| Cold mornings | Climate and scheduled start research, subject to independent safety review |
| Camping | Optional cameras, camera cleaning and compressor monitoring |
| Parking | Optional GNSS and authenticated connectivity |

## How it fits together

```mermaid
flowchart LR
 A[Phone or dashboard] --> B[Optional gateway]
 B --> C[Protected modular control box]
 C --> D[Vehicle adapter]
 D --> E[Original vehicle electronics: passive first]
 C --> F[Optional accessory modules]
```

## Control box concept

```mermaid
flowchart TB
 P[Protected 12 V supply] --> M[Low-power controller]
 M --> T[Isolated or protected vehicle interface]
 M --> G[Optional connectivity]
 M --> S[Optional sensor interface]
```

A removable enclosure in a dry, protected cabin location is a concept, not an approved installation point. Exact harness, power protection, mounting and network compatibility require vehicle-specific inspection. No wiring or actuation is authorized by this guide.

## Validation

Confirm engine, trim, region and electronics variant; start with bench simulation and passive capture. Enable each capability only after independent validation. Original controls remain available. No immobilizer bypass or safety-critical control.

[Request vehicle support](https://github.com/rkirmizi/OpenCarBridge/issues/new?template=vehicle-support.yml)
