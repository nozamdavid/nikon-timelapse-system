#!/usr/bin/env python3
"""Own-source Pi GPIO17 shutter relay and Moonraker remote method."""
import argparse
import json
import logging
import signal
import time
from contextlib import closing
from urllib.request import urlopen

import gpiod
from gpiod.line import Bias, Direction, Value

GPIO = 17
PULSE_SECONDS = 0.180
SHOT_METHOD = "nikon_timelapse_shot"
FINISHED = {"standby", "complete", "cancelled", "error"}


def pulse(line):
    line.set_value(GPIO, Value.ACTIVE)
    try:
        time.sleep(PULSE_SECONDS)
    finally:
        line.set_value(GPIO, Value.INACTIVE)


def request(connection, payload):
    connection.send(json.dumps(payload))
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        reply = json.loads(connection.recv(timeout=deadline - time.monotonic()))
        if reply.get("id") == payload["id"]:
            if "error" in reply:
                raise RuntimeError(reply["error"])
            return
    raise TimeoutError(payload["method"])


def macro_events(host):
    from websockets.exceptions import WebSocketException
    from websockets.sync.client import connect

    while True:
        try:
            with connect(f"ws://{host}:7125/websocket", open_timeout=3, close_timeout=1, proxy=None) as ws:
                request(ws, {"jsonrpc": "2.0", "id": 1, "method": "server.connection.identify", "params": {"client_name": "nikon-timelapse", "version": "1", "type": "agent", "url": "http://localhost"}})
                request(ws, {"jsonrpc": "2.0", "id": 2, "method": "server.register_remote_method", "params": {"method": SHOT_METHOD}})
                logging.info("Registered %s", SHOT_METHOD)
                while True:
                    try:
                        message = json.loads(ws.recv(timeout=1))
                    except TimeoutError:
                        continue
                    if message.get("method") == SHOT_METHOD:
                        yield "macro"
        except (OSError, ValueError, TimeoutError, WebSocketException) as exc:
            logging.warning("Moonraker unavailable: %s", exc)
            time.sleep(2)


def layer_events(host):
    previous = None
    while True:
        try:
            with urlopen(f"http://{host}:7125/printer/objects/query?print_stats&timelapse", timeout=2) as response:
                status = json.load(response)["result"]["status"]
            stats = status.get("print_stats") or {}
            layer = (stats.get("info") or {}).get("current_layer")
            active = (status.get("timelapse") or {}).get("is_active")
            state = stats.get("state")
            if active and state not in FINISHED and layer is not None and layer != previous:
                previous = layer
                yield "layer"
            elif state in FINISHED:
                previous = None
        except (OSError, ValueError, KeyError) as exc:
            logging.warning("U1 status unavailable: %s", exc)
        time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--u1-host", required=True)
    parser.add_argument("--source", choices=("macro", "layer"), default="macro")
    parser.add_argument("--mode", choices=("dry-run", "armed"), default="dry-run")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    stopping = False
    manual = False

    def stop(_signal, _frame):
        nonlocal stopping
        stopping = True

    def manual_shot(_signal, _frame):
        nonlocal manual
        manual = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGUSR1, manual_shot)
    settings = gpiod.LineSettings(direction=Direction.OUTPUT, bias=Bias.PULL_DOWN, output_value=Value.INACTIVE)
    events = macro_events(args.u1_host) if args.source == "macro" else layer_events(args.u1_host)
    with gpiod.request_lines("/dev/gpiochip0", {GPIO: settings}, consumer="nikon-timelapse") as line:
        for event in events:
            if stopping:
                break
            if manual or (event and args.mode == "armed"):
                manual = False
                pulse(line)
                logging.info("Shutter pulse sent for %s", event or "manual test")
            elif event:
                logging.info("Dry-run event %s", event)


if __name__ == "__main__":
    main()
