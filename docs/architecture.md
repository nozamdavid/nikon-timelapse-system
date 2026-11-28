# Architecture

The physical camera shutter creates each exposure. The capture service runs
`gphoto2 --set-config capturetarget=Memory card --keep --filename ...
--capture-tethered`, which leaves originals on the camera card and writes
downloads into a local staging directory. A transfer loop copies each staged
file to the NFS destination using a temporary `.partial` name followed by
`os.replace`. Files remain staged after a network failure and are retried on
the next pass. Transfers are attempted only when `/mnt/nikon-nas` reports the
expected NFS source `STORAGE_HOST:/export/nikon-z6`.

The dashboard reads the JSON status file and is intentionally local-only.
Klipper invokes `NIKON_TIMELAPSE_SHOT` from the parked-shot macro. The C3
listener is optional and accepts a line-based `SHOT` command over UART.
