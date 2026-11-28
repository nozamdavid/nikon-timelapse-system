#!/usr/bin/env python3
"""Run physical-shutter Nikon tethering with durable local staging."""
import os
import signal
import subprocess
import time
from pathlib import Path

STAGE = Path(os.environ.get("NIKON_STAGE", "/var/lib/nikon-timelapse/staging"))
DEST = Path(os.environ.get("NIKON_DESTINATION", "/mnt/nikon-nas"))
GPHOTO = os.environ.get("NIKON_GPHOTO", "gphoto2")
POLL_SECONDS = float(os.environ.get("NIKON_TRANSFER_INTERVAL", "15"))
running = True


def stop(_signal, _frame):
    global running
    running = False


stable_sizes = {}


def transfer_ready_files():
    DEST.mkdir(parents=True, exist_ok=True)
    now = time.time()
    for source in sorted(STAGE.glob("*")):
        if not source.is_file() or source.name.endswith(".partial"):
            continue
        size = source.stat().st_size
        previous = stable_sizes.get(source)
        stable_sizes[source] = size
        if previous != size or now - source.stat().st_mtime < 2:
            continue
        temporary = DEST / f".{source.name}.partial"
        source.replace(temporary)
        temporary.replace(DEST / source.name)


def main():
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    STAGE.mkdir(parents=True, exist_ok=True)
    transfer_ready_files()
    command = [
        GPHOTO,
        "--set-config", "capturetarget=Memory card",
        "--keep",
        "--filename", str(STAGE / "%Y%m%dT%H%M%S-%n.%C"),
        "--capture-tethered",
    ]
    process = subprocess.Popen(command)
    try:
        while running:
            transfer_ready_files()
            time.sleep(POLL_SECONDS)
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGUSR2)
            try:
                process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
        transfer_ready_files()


if __name__ == "__main__":
    main()
