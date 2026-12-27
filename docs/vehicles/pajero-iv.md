# 2015 Mitsubishi Pajero IV 3.2 DI-D

[Project home](../../README.md) | [Türkçe ana sayfa](../../README.tr.md)

![GO WILD expedition — target vehicle appearance](../assets/pajero-iv/Red%20Go%20Wild%20Mountain%20Expedition-1.png)

![GO WILD expedition — additional concept view](../assets/pajero-iv/Red%20Go%20Wild%20Mountain%20Expedition-2.png)

*GO WILD — AI-generated target styling concept, not a validated vehicle modification.*

![Reference vehicle](../assets/pajero-iv/vehicle.jpg)

Reference photograph: [Navigator84](https://commons.wikimedia.org/wiki/File:Mitsubishi_Pajero_IV_LWB_facelift_China_2015-04-13.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). 


**Planned — not verified on a physical vehicle.**

Imagine adding modern comfort to your existing vehicle without replacing its original controls.

## GO WILD — Stay Connected

**Adventure is in our nature. Technology is our advantage.**

A passion for adventure does not mean leaving the benefits of modern technology behind. OpenCarBridge aims to preserve the Pajero's mechanical character while bringing modern convenience, connectivity and thoughtfully validated features to the journey.

The GO WILD expedition concept pairs the Pajero IV with a matching ÇarpışanTürk off-road trailer, coordinated livery, roof cargo, auxiliary lighting and recovery equipment. These are styling aspirations, not tested modifications or included OpenCarBridge hardware. Equipment fitment, road legality and towing limits require separate verification.

**Go Wild. Stay Connected.**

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

![Original enclosure concept](../assets/pajero-iv/enclosure.png)

Concept artwork — not a validated installation.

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
