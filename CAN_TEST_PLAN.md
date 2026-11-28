# CAN_TEST_PLAN.md — the online test procedure (Path A + Path B)

Two demos that matter. Both run in a browser for $0. A third (bus-off recovery) is
**not** available online — see Demo 3.

## Demo 1 — Priority arbitration (the money demo) — Path A, `can-lab.html`

**The concept:** in CAN, a numerically lower ID = higher priority. If two nodes transmit at
the same instant, the lower ID wins *without either frame being corrupted* — the loser simply
backs off and retries. Interviewers ask about this constantly.

**Procedure:**
1. Open `can-lab.html` in a browser. Click **Start bus**.
2. Click **Force collision**. Node 1 fires ID `0x100`, Node 2 fires ID `0x180`, in the same slot.
3. Read the arbitration panel: it shows both IDs in binary with the first differing bit
   highlighted — `0x100 = 00100000000`, `0x180 = 00110000000`. At bit 7, Node 1 sends
   dominant `0` while Node 2 sends recessive `1`, so Node 1 wins. The log shows Node 2's
   frame as "LOST arbitration — retrying", then its retry delivers.
4. Check **Swap demo IDs** and click **Force collision** again — now Node 1 sends `0x180`
   and Node 2 sends `0x100`. Node 2 wins. Priority follows the ID, not the node.

**What to say in an interview:** "Lower ID wins because CAN uses wired-AND arbitration — a
dominant 0 bit overwrites a recessive 1 bit on the bus, so the node transmitting the lower ID
literally out-signals the other, bit by bit, with no collision and no re-transmission penalty."

**Record it:** screenshot the arbitration panel + the log showing the loser retrying. That is
your demo evidence.

## Demo 2 — Bus-load measurement — Path A + Path B

**The concept:** automotive networks are budgeted like power supplies — every message's
worst-case load is accounted for so the bus never saturates.

**Path A procedure:**
1. Run the lab normally (0x100 @ 50 Hz, 0x200 @ 10 Hz). Read the bus-load meter.
2. Expected: ~60 frames/s × 63 bits (DLC=2: 47 + 16) ÷ 500,000 ≈ **0.76%**.
3. Sanity-check the math yourself: `load % = frames/s × bits/frame ÷ bitrate × 100`.

**Path B procedure:**
1. Run `can_lab_colab.py` (Colab or local Python). It runs 10 s and prints the results.
2. Expected: ~600 frames received by Node 3 (~500 × 0x100 + ~100 × 0x200), measured load
   ≈ **0.75%**. A few frames short of 600 at shutdown is normal — the script says so.
3. Verified run (Oct 14, 2026, python-can 4.6.1): 592 frames, 0.75% load.

**Paper exercise (label it as calculation, NOT measurement):**
- If Node 1 were cranked to 500 Hz, load would be ~(500 + 10) × 63 ÷ 500,000 ≈ 6.4%.
- With 8-byte frames instead (111 bits nominal, ~130 worst case with stuffing), 60 frames/s
  would be ~1.3% nominal / ~1.6% worst case. Real vehicle buses run 30–70%.
- Interview line: "If the bus got hot, I'd shed the lowest-priority IDs first" — i.e. the
  highest numeric IDs, like 0x200 status, before 0x100 powertrain.

## Demo 3 — Bus-off error recovery — NOT available online (honest gap)

Bus-off recovery is a **TWAI hardware-controller** behaviour (transmit-error counter past 255
→ node disconnects → `twai_initiate_recovery()` rejoins after 128 × 11 recessive bits).
Neither the browser lab nor python-can's virtual bus models error counters, so this demo
**cannot** be done in the online version. It stays in the archived hardware plan
(`hardware-version/CAN_TEST_PLAN.md`, Demo 3) for the future bench build.

**Do not claim bus-off recovery from the online version.** The done criteria below reflect this.

## Done criteria (for the GitHub repo + resume bullet)

- [ ] 3 nodes exchanging frames in `can-lab.html`, log visible (screenshot)
- [ ] Arbitration demo recorded (screenshot of the arbitration panel + retry in the log)
- [ ] Arbitration demo repeated with swapped IDs (screenshot showing the winner flips)
- [ ] Bus-load % measured in both paths and noted in the README (Path A meter + Path B output)
- [ ] `can_lab_colab.py` run once (Colab or local) with output saved
- [ ] Short screen recording of the lab (phone or screen capture — show the LED bar responding
      to the throttle slider)

**Explicitly NOT claimed from the online version:** hardware CAN, TWAI on ESP32, transceiver
wiring/termination, error frames, bus-off recovery, bench measurements on real silicon.
