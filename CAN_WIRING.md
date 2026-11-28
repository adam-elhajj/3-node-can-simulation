# CAN_WIRING.md — virtual wiring (no hardware)

There are no wires in this version. The "wiring" is: three nodes attached to one simulated bus.
This page explains how each node connects in each path, what the simulation abstracts away,
and why Wokwi is not the path.

## Path A — `can-lab.html`: the bus lives in the page

Open the file and the bus exists. The three nodes are software objects in the page:

```
Node 1 (0x100 @ 50 Hz) ──┐
                          ├──►  simulated CAN bus (500 kbps)  ──►  Node 3 log + bus-load meter
Node 2 (0x200 @ 10 Hz) ──┘
```

- **Node 1 → bus:** throttle value (auto-sweep 0–100, or the slider) queued as a 2-byte frame.
- **Node 2 → bus:** reads the latest 0x100 throttle, updates the on-screen LED bar, queues a
  2-byte status frame with the LED count.
- **Bus → Node 3:** every delivered frame is appended to the log table; the bus-load meter
  sums frame bits over a rolling 1-second window.
- **Arbitration:** when two frames are queued in the same collision window, the bus compares
  their IDs bit by bit (MSB first). The first differing bit decides: the frame transmitting
  dominant `0` wins; the loser is re-queued for the next slot. This is exactly the CAN
  wired-AND rule — implemented in `arbitrate()` in the page's script.

No diagram.json, no COM ports, no accounts. The file works from `file://` with no network.

## Path B — `can_lab_colab.py`: the bus is python-can's virtual interface

```
Node 1 thread ──► can.Bus('vcan0', interface='virtual') ──┐
Node 2 thread ──► can.Bus('vcan0', interface='virtual') ──┤──► Node 3 thread logs all
Node 2 RX      ◄── can.Bus('vcan0', interface='virtual') ──┘
```

- Each node gets its **own** `can.Bus` object on the **same** virtual channel (`'vcan0'`).
  Per the python-can docs, "any VirtualBus instances connecting to the same channel (from
  within the same Python process) will receive each other's messages"
  ([python-can virtual interface docs](https://python-can.readthedocs.io/en/stable/interfaces/virtual.html)).
- The virtual bus is a **message queue**, not a wire: it does not model bit-level arbitration,
  dominant/recessive signalling, ACK slots, error frames, or bus-off. Frames deliver in send
  order. That is why the arbitration demo lives in Path A, not here.
- Threading: one thread per node, plus the main thread. `bus.recv(timeout=...)` keeps each
  thread responsive so `stop` works cleanly.

## What the simulation abstracts away (know this for interviews)

A real CAN network also has these. The online version does **not** model them — know they exist
so you never claim otherwise:

| Real hardware concept | Modelled online? | Where to learn it |
|---|---|---|
| Differential CANH/CANL + transceiver (SN65HVD230) | ❌ No | `hardware-version/CAN_WIRING.md` |
| 120Ω termination at both bus ends | ❌ No | `hardware-version/CAN_WIRING.md` |
| Dominant/recessive physical signalling | ⚠️ Rule only — Path A models the arbitration *outcome*, not voltages | `can-lab.html` arbitration panel |
| ACK slot, error frames, TEC/REC counters, bus-off | ❌ No | `hardware-version/CAN_TEST_PLAN.md` (Demo 3) |
| Bit stuffing | ⚠️ Reported as nominal bits; worst-case (~130 bits for 8-byte frames) noted, not simulated | `CAN_TEST_PLAN.md` Demo 2 |

## Why not Wokwi? (verified Oct 14, 2026)

Wokwi's own ESP32 docs list TWAI as 🟡 "Partial implementation / work in progress" for every
ESP32 variant ([docs.wokwi.com/guides/esp32](http://docs.wokwi.com/guides/esp32)). There is no
verified Wokwi path to wire multiple ESP32s to a shared virtual CAN bus, and TWAI code that
compiles in Wokwi proves nothing about bus behaviour. Wokwi is great for GPIO/UART/SPI/I2C
practice — just not for this project.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `can-lab.html` shows a blank page | The file was opened in an editor preview, not a browser. Open it in Chrome/Edge/Firefox/Safari directly. |
| "Start bus" does nothing visible | Check the browser console (F12) for errors; the log table fills once frames deliver. |
| Colab: `ModuleNotFoundError: No module named 'can'` | The `!pip install python-can` cell wasn't run first (or its run finished with an error). Re-run it. |
| Colab: frames stop at exactly 10 s | By design — `RUN_SECONDS = 10`. Raise it in the script to run longer. |
| Node 3 count is a few frames below 600 | By design — a couple of frames can be in flight when the 10 s window ends. The script says this in its own output. |

## Interview-ready facts this virtual wiring teaches you

- Why CAN arbitration needs no central master: dominant `0` beats recessive `1`, bit by bit.
- Why a lower numeric ID = higher priority, and why that guarantees the winner's frame is
  never corrupted (the loser stops transmitting before the data field).
- Why bus load is budgeted: every frame costs `47 + 8×DLC` bits (before stuffing), so you can
  compute load from a message list before touching hardware.
- What a virtual bus can and cannot prove — the difference between a message queue and a wire.
