# Automotive bench design — POC v0.1

Status: proposed; no hardware measurements or vehicle validation. Refs #8 and #21.

## Candidate comparison

| Candidate | CAN | Local connectivity | Tradeoff |
|---|---|---|---|
| ESP32-C3 | Classical CAN via TWAI and external transceiver | BLE, Wi-Fi | Initial candidate; measure board-level standby current |
| ESP32-S3 | Classical CAN via TWAI and external transceiver | BLE, Wi-Fi | More compute and memory; evaluate power cost |
| STM32G0B1 | FDCAN with external transceiver | External BLE required | Alternative for dedicated low-power controller |

Verify exact part, datasheet, temperature grade, errata and peripheral support before purchasing. No production selection yet.

## Protected bench architecture

Current-limited isolated 12 V bench supply → fuse → reverse-polarity and transient protection → automotive-rated regulator → MCU and CAN transceiver. Evaluate automotive-qualified transceivers with standby and hardware silent mode. Keep transmitter physically inhibited for the passive POC; software listen-only is additional defense. Use an isolated synthetic CAN network with correct termination; do not add termination to an existing vehicle network. No vehicle connection until bench review.

## Power budget

Proposed total parked-current target: at most 1 mA at the 12 V input, including regulator and transceiver. At 1 mA, 30 days consumes 0.72 Ah; at 10 mA, 7.2 Ah. These are arithmetic estimates, not measured results. BLE availability and wake latency must be measured separately; continuous connectivity may require revising the budget.

## Acceptance matrix

| Test | Proposed acceptance | Result |
|---|---|---|
| Sleep current | <= 1 mA after stabilization; record voltage, temperature and board revision | Pending |
| Passive capture | Receive known synthetic frames without driving bus or ACK | Pending |
| Reset / watchdog | Hardware transmit inhibition maintained | Pending |
| Brownout / power cycle | No unintended output or bus drive | Pending |
| Bus disconnect / malformed input | No actuation; bounded recovery and explicit unavailable state | Pending |
| Wake and BLE | Record latency, current profile and duty cycle | Pending |

Record equipment, firmware revision, raw traces and repeat measurements. Automotive transient qualification and road use are outside this bench POC. Do not inject faults into a vehicle. Issue #8 remains open until physical measurements and review are recorded.
