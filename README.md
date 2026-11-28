# Nikon Z6 timelapse system

Raspberry Pi capture and transfer service for a tethered Nikon Z6. The Pi uses
`gphoto2` with the physical shutter and `--keep`, stages files locally, then
retries an atomic copy to a configured NFS destination. A GPIO17 active-high relay pulse (180 ms) is available
for the parked shot macro.

## Layout

- `pi/capture.py` capture, staging, and retryable transfer service
- `pi/dashboard.py` minimal local status page
- `pi/systemd/` service units
- `klipper/nikon_timelapse.cfg` macros for a parked shot
- `checks/rehearsal.sh` dependency-free dry-run rehearsal

## Deployment

Install `gphoto2`, Python 3, `python3-gpiod`, and `python3-websockets` on the Pi. Copy
`deploy/nikon-timelapse.env.example` to `/etc/default/nikon-timelapse`, edit the
paths and NFS source, and create `/etc/default/nikon-relay` with the printer
host. Install the units from `pi/systemd`. The camera connects over USB.

```sh
sudo install -d /opt/nikon-timelapse
sudo cp -a . /opt/nikon-timelapse/
sudo install -m 0644 deploy/nikon-timelapse.env.example /etc/default/nikon-timelapse
sudo install -m 0644 deploy/nikon-relay.env.example /etc/default/nikon-relay
sudo cp pi/systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now nikon-capture.service nikon-dashboard.service
```


## Current hardware wiring

For the ARCELI relay, connect Pi physical pin 1 to VCC, pin 6 to GND, and GPIO17 on physical pin 11 to IN. For the PC817 board, connect GPIO17 to IN+, Pi ground to IN-, and use the isolated OUT and output GND terminals for the Nikon shutter pair after bench testing. Leave PC817 VCC unused in the isolated contact configuration.

The Pi is the capture computer. The storage server only needs to export the configured NFS path.

## Release checks

```sh
cd /opt/nikon-timelapse
bash checks/rehearsal.sh
python3 -m py_compile pi/capture.py pi/relay.py pi/dashboard.py
```

The Raspberry Pi implementation is the supported capture path.

Review [`docs/deployment-handover.md`](docs/deployment-handover.md) before replacing an existing camera process.

## Deployment verification

The deployment handover is covered in the runbook. Runtime addresses, mount sources, and service paths are supplied through environment files.

The refreshed SolidCraft export package is under `enclosure-solidcraft/`. It contains ARCELI and PC817 base and lid STLs plus a verified native SolidCraft mesh and [export notes](enclosure-solidcraft/EXPORT_NOTES.md). SolidCraft opened the source and exposed the expected bodies. The native export was recovered from SolidCraft's literal-path output and copied into this package.
