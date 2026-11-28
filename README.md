# 3-Node CAN 2.0 Simulation

A 3-node CAN 2.0 network at 500 kbps, implemented as a browser simulation and a python-can virtual bus.

## Results

- **Arbitration:** 0x100 beats 0x180 at bit 7 in a forced collision. Swapping the IDs flips the winner to Node 2, confirming priority follows the ID, not the node.
- **Bus load, browser lab:** nominal **0.76%** at 500 kbps (60 frames/s x 63 bits / 500,000). Measured 0.74-0.77% across runs.
- **Bus load, python-can:** **0.75%** at 500 kbps, **594 frames** received by Node 3 in 10 s, 37,422 bits total.
- **Frame rate:** 60 frames/s, 50 Hz powertrain plus 10 Hz body status.

Verified Nov 27, 2026. Screenshots in `screenshots/`.

## Architecture

| Node | ID | Rate | Function |
|---|---|---|---|
| Node 1, Powertrain | 0x100 | 50 Hz | Transmits throttle, 0 to 100, 2-byte frames |
| Node 2, Body | 0x200 | 10 Hz | Follows throttle with a 5-LED gauge, transmits status |
| Node 3, Diagnostics | listens | - | Logs every frame, measures bus load over a rolling 1 s window |

## Run it

No install, no account, no hardware.

1. Open `can-lab.html` in a browser.
2. Click **Start bus**.
3. Click **Force collision**.

The arbitration panel shows both IDs in binary, with the first differing bit highlighted: 0x100 = 00100000000, 0x180 = 00110000000. Check **Swap demo IDs** and click **Force collision** again to verify the winner flips.

![Arbitration: 0x100 beats 0x180 at bit 7, 0.74% load, 244 frames at 4.1 s](screenshots/02-arbitration-0x100-wins-clean.png)

![Arbitration swapped: 0x100 wins on Node 2, 0.77% load, 309 frames at 5.2 s](screenshots/03-arbitration-swapped-0x100-wins-node2.png)

![Running bus: 0.77% load, 182 frames at 3.0 s](screenshots/01-running-bus-load-clean.png)

## python-can

```bash
pip install python-can
python3 can_lab_colab.py
```

Runs 10 seconds on a virtual bus. Output is in `pathB-python-can-output.txt`.

The virtual bus is a message queue and does not model bit-level arbitration. The arbitration demo is in the browser lab. See `CAN_WIRING.md` for what each path models.

## Technical notes

CAN uses wired-AND arbitration: a dominant 0 beats a recessive 1. A lower ID therefore has higher priority, and a collision does not corrupt a frame. The loser backs off and retries.

Bus load is calculated as frames per second x bits per frame / bitrate. Here: 60 frames/s x 63 bits / 500,000 = 0.76%. Load management follows the same rule: shed the lowest-priority IDs first, the highest numeric IDs, before touching 0x100 powertrain.

## Measured results

| Check | Expected | Measured, Nov 27, 2026 |
|---|---|---|
| Bus load, browser lab | 0.76% nominal | 0.77%, 182 frames in 3.0 s (screenshot 01); 0.74%, 244 frames in 4.1 s (screenshot 02) |
| Bus load, python-can | 0.76% | 0.75%, 594 frames in 10 s |
| Arbitration, 0x100 vs 0x180 | 0x100 wins at bit 7 | Node 1 wins, bit 7 |
| Arbitration, swapped IDs | Winner flips | Node 2 wins with 0x100 |

## What this is

Software simulation and virtual bus. Not hardware CAN, not an ESP32 TWAI controller, not a transceiver or termination test, and does not model error frames or bus-off recovery.

## Files

- `can-lab.html` - browser lab, arbitration demo and bus-load meter
- `can_lab_colab.py` - python-can virtual bus, 3 nodes, 10-second run
- `CAN_TEST_PLAN.md` - demos and verification criteria
- `CAN_WIRING.md` - node connections and modelling limits
- `screenshots/` - verified run, Nov 27, 2026

## Author

Adam El Hajj, Electrical and Computer Engineering, University of Windsor. Seeking a Summer 2027 electrical engineering co-op in Windsor, Ontario. Portfolio: https://adam-elhajj.github.io/
