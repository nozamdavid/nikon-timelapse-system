# Architecture

The capture process takes one shot per interval. It pulses GPIO17 before the
capture when requested, invokes `gphoto2 --capture-image-and-download --keep`,
and moves the resulting file into a local staging directory. A transfer loop
copies each staged file to the NFS destination using a temporary `.partial`
name followed by `os.replace`. Files remain staged after a network failure and
are retried on the next pass.

The dashboard reads the JSON status file and is intentionally local-only.
Klipper invokes `NIKON_PARKED_SHOT` over its normal macro mechanism. The C3
listener is optional and accepts a line-based `SHOT` command over UART.
