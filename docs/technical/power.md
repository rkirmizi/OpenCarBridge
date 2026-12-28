# Power budget

Proposed parked target: total 12 V input current <= 1 mA. Consumption (Ah) = current (mA) × hours / 1000.

| Current | 24 hours | 30 days |
|---|---:|---:|
| 1 mA | 0.024 Ah | 0.72 Ah |
| 5 mA | 0.12 Ah | 3.6 Ah |
| 10 mA | 0.24 Ah | 7.2 Ah |

Calculated, not measured. Budget regulator quiescent current, MCU, transceiver, BLE duty cycle, optional LTE/GNSS and leakage separately. Record input voltage, temperature, wake latency and average/peak current. Battery condition and existing vehicle loads are additional constraints.
