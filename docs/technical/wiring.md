# Common wiring concept

```mermaid
flowchart LR
 A[Isolated bench supply] --> B[Fuse and input protection]
 B --> C[Regulator]
 C --> D[MCU]
 C --> E[Silent CAN transceiver]
 E --> D
 F[Synthetic CAN bench bus] --> E
```

Logical diagram only; not a pin-level schematic. Physically inhibit transmission during passive tests. Define connector pinout, wire gauge, fuse rating, grounding, harness routing and test points after component selection. No vehicle connection or added termination without verified vehicle-specific design.
