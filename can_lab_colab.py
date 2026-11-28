# can_lab_colab.py — 3-node CAN traffic with python-can's virtual bus
# ----------------------------------------------------------------------
# Runs in Google Colab (free, browser-based) OR on any local Python.
#
# Colab: open a new notebook at https://colab.research.google.com,
# paste the two lines below into the first cell and run it, then paste
# the rest of this file into the next cell and run that.
#   !pip install python-can
#   (then paste everything below this header)
#
# Local:  python3 can_lab_colab.py   (needs: pip install python-can)
#
# HONESTY — what this is and is not:
# * python-can's "virtual" interface is a pure-Python, in-process message
#   queue. It is NOT a hardware CAN controller and does NOT model
#   bit-level arbitration: if two nodes send at the same instant, both
#   messages are simply queued and delivered in send order. There is no
#   dominant/recessive bit fight on a virtual bus.
# * The true bitwise-arbitration demo lives in can-lab.html, which models
#   arbitration explicitly. This script covers the real python-can API,
#   multi-node message flow, and bus-load measurement.
# * Do not describe either as hardware CAN work. See README.md for the
#   honest resume wording.
#
# Nodes (same roles/IDs/rates as the HTML lab):
#   Node 1 powertrain: 0x100 @ 50 Hz, data = [throttle 0..100, seq]
#   Node 2 body:       0x200 @ 10 Hz, data = [LED count 0..5, status]
#   Node 3 diagnostics: logs every frame, measures bus load

import threading
import time

import can

CHANNEL = "vcan0"
RUN_SECONDS = 10
BITRATE = 500_000  # bits/s — the rate the load math assumes


def frame_bits(dlc: int) -> int:
    """Standard CAN 2.0B frame bits before bit stuffing:
    SOF(1)+ID(11)+RTR(1)+IDE(1)+r0(1)+DLC(4)+Data(8*DLC)
    +CRC(15)+CRC-delim(1)+ACK(1)+ACK-delim(1)+EOF(7)+IFS(3) = 47 + 8*DLC."""
    return 47 + 8 * dlc


def arbitration_rule(id_a: int, id_b: int) -> int:
    """The CAN priority rule, evaluated in code: numerically lower ID wins.
    This is a RULE CHECK, not a bus simulation — the virtual bus does not
    arbitrate. The real bitwise demo is in can-lab.html."""
    return min(id_a, id_b)


def throttle_sweep(t: float) -> int:
    """Triangle sweep 0 -> 100 -> 0 over 10 s (stands in for a potentiometer)."""
    phase = (t / 10.0) % 2.0
    return round(phase * 100) if phase < 1 else round((2 - phase) * 100)


def node1_powertrain(bus: can.Bus, stop: threading.Event, t0: float) -> None:
    """Broadcast throttle on 0x100 at 50 Hz."""
    seq = 0
    while not stop.is_set():
        throttle = throttle_sweep(time.monotonic() - t0)
        msg = can.Message(
            arbitration_id=0x100, data=[throttle, seq & 0xFF],
            is_extended_id=False,
        )
        try:
            bus.send(msg)
        except can.CanError as exc:
            print(f"[Node 1] send failed: {exc}")
        seq += 1
        time.sleep(0.020)  # 50 Hz


def node2_body(rx_bus: can.Bus, tx_bus: can.Bus, stop: threading.Event) -> None:
    """Listen for 0x100, update the LED-bar count, send status on 0x200 @ 10 Hz."""
    leds = 0
    last_tx = time.monotonic()
    while not stop.is_set():
        msg = rx_bus.recv(timeout=0.01)
        if msg is not None and msg.arbitration_id == 0x100 and len(msg.data) >= 1:
            leds = min(5, round(msg.data[0] / 20))
        if time.monotonic() - last_tx >= 0.100:  # 10 Hz
            status = can.Message(
                arbitration_id=0x200, data=[leds, 0x01], is_extended_id=False
            )
            try:
                tx_bus.send(status)
            except can.CanError as exc:
                print(f"[Node 2] send failed: {exc}")
            last_tx = time.monotonic()


def node3_diagnostics(bus: can.Bus, stop: threading.Event, frames: list) -> None:
    """Promiscuous logger: record every frame for the bus-load measurement."""
    while not stop.is_set():
        msg = bus.recv(timeout=0.05)
        if msg is not None:
            frames.append(msg)
            print(
                f"[{msg.timestamp:8.3f}] ID 0x{msg.arbitration_id:03X} "
                f"DLC {msg.dlc} data {list(msg.data)}"
            )


def main() -> None:
    # One Bus object per node, all on the same virtual channel.
    bus1 = can.interface.Bus(CHANNEL, interface="virtual")
    bus2_rx = can.interface.Bus(CHANNEL, interface="virtual")
    bus2_tx = can.interface.Bus(CHANNEL, interface="virtual")
    bus3 = can.interface.Bus(CHANNEL, interface="virtual")

    stop = threading.Event()
    frames: list = []
    t0 = time.monotonic()

    threads = [
        threading.Thread(target=node1_powertrain, args=(bus1, stop, t0)),
        threading.Thread(target=node2_body, args=(bus2_rx, bus2_tx, stop)),
        threading.Thread(target=node3_diagnostics, args=(bus3, stop, frames)),
    ]
    for t in threads:
        t.start()
    time.sleep(RUN_SECONDS)
    stop.set()
    for t in threads:
        t.join()
    for b in (bus1, bus2_rx, bus2_tx, bus3):
        b.shutdown()

    # --- Results ---
    n = len(frames)
    bits = sum(frame_bits(m.dlc) for m in frames)
    load = bits / (BITRATE * RUN_SECONDS) * 100
    print(f"\nFrames received by Node 3 in {RUN_SECONDS} s: {n}")
    print(f"Nominal bits on the wire: {bits}")
    print(f"Measured bus load (nominal, excl. bit stuffing): {load:.2f}%")
    print(f"Expected frames: ~{50 * RUN_SECONDS} x 0x100 + ~{10 * RUN_SECONDS} x 0x200 "
          f"= ~{60 * RUN_SECONDS} (Node 3 may miss a couple at shutdown)")
    print(f"Arbitration rule check: min(0x100, 0x180) = 0x{arbitration_rule(0x100, 0x180):03X} "
          f"wins (rule only — virtual bus does not arbitrate; see can-lab.html)")


if __name__ == "__main__":
    main()
