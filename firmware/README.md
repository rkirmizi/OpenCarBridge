# Portable firmware core

C++17 host-testable core with a receive-only CAN interface and injected fake driver.
No hardware access or transmission is implemented. Faults latch until core
reinitialization. This is a starting point, not a validated automotive controller.

Run on a host:
```sh
c++ -std=c++17 -Wall -Wextra -Werror -Ifirmware/include firmware/tests/core_test.cpp -o /tmp/ocb-core-test
/tmp/ocb-core-test
```

Future hardware adapters implement the same interface. Reuse behavioral tests
with an isolated bench fixture; electrical silence, timing, sleep current and
watchdog behavior require separate hardware tests. No vehicle connection yet.

## Core API example

The receive-only interface is injected so host tests never depend on an operating
system CAN socket or physical transceiver:

```cpp
ocb::FakeCanReader reader;
ocb::Core core(reader);
core.start();
core.poll();
```

The fake reader may return timestamped frames and faults. The core latches faults
until reinitialization and exposes no transmit method. This is a software
behavioral foundation, not a vehicle controller.
