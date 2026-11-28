# 3-Node CAN 2.0 Simulation

A 3-node CAN 2.0 network, simulated in the browser and in Python. Built to learn how CAN arbitration and bus load actually work, not just to list CAN on a resume.

**Result, measured Nov 27, 2026:** 0x100 beats 0x180 at bit 7 in a forced collision, and the winner flips when the IDs swap. Bus load is 0.76% in the browser lab and 0.75% with python-can, at 500 kbps.

## What it does

| Node | ID | Rate | Job |
|---|---|---|---|
| Node 1, Powertrain | 0x100 | 50 Hz | Sends throttle, 0 to 100 |
| Node 2, Body | 0x200 | 10 Hz | Follows throttle with a 5-LED gauge, sends status |
| Node 3, Diagnostics | listens | - | Logs every frame, measures bus load |

## Try it in 2 minutes

No install, no account, no hardware.

1. Open `can-lab.html` in a browser.
2. Click **Start bus**.
3. Click **Force collision**.

You will see 0x100 win over 0x180, bit by bit, with the first differing bit highlighted. Check **Swap demo IDs** and click it again. Now Node 2 wins with 0x100. Priority follows the ID, not the node.

![Arbitration: 0x100 beats 0x180 at bit 7](screenshots/02-arbitration-0x100-wins.png)

![Running bus: 0.76% load, 185 frames at 3.1 s](screenshots/01-running-bus-load.png)

## The other path: python-can

```bash
pip install python-can
python3 can_lab_colab.py
```

Runs 10 seconds on a virtual bus. Nov 27, 2026 run: 594 frames received by Node 3, 37,422 bits, **0.75% bus load**. Full output is in `pathB-python-can-output.txt`.

The virtual bus is a message queue. It does not model bit-level arbitration, so the arbitration demo lives in the browser lab, not here. See `CAN_WIRING.md` for what each path models and what it does not.

## Why this matters

CAN uses wired-AND arbitration. A dominant 0 beats a recessive 1. That is why a lower ID has higher priority, and why a collision does not corrupt a frame. The loser backs off and retries.

Bus load is a budget, like power. Here it is 60 frames per second x 63 bits per frame / 500,000, about 0.76%. If the bus got hot, I would shed the lowest-priority IDs first, the highest numeric IDs, before touching 0x100 powertrain.

## Measured results

| Check | Expected | Measured, Nov 27, 2026 |
|---|---|---|
| Bus load, browser lab | about 0.76% | 0.76% |
| Bus load, python-can | about 0.76% | 0.75%, 594 frames in 10 s |
| Arbitration, 0x100 vs 0x180 | 0x100 wins at bit 7 | Node 1 wins, bit 7 |
| Arbitration, swapped | winner flips | Node 2 wins with 0x100 |

## What this is not

This is a software simulation and a virtual bus. It is not hardware CAN, not an ESP32 TWAI controller, not a transceiver or termination test, and it does not model error frames or bus-off recovery. I say that here so the work is judged on what it actually proves.

## Files

- `can-lab.html` - browser lab, arbitration demo and bus-load meter
- `can_lab_colab.py` - python-can virtual bus, 3 nodes, 10-second run
- `CAN_TEST_PLAN.md` - the two demos and the done criteria
- `CAN_WIRING.md` - how the nodes connect in each path, and what is abstracted away
- `screenshots/` - verified run, Nov 27, 2026

## Author

Adam El Hajj, Electrical and Computer Engineering, University of Windsor. Seeking a Summer 2027 electrical engineering co-op in Windsor, Ontario. Portfolio: https://adam-elhajj.github.io/
