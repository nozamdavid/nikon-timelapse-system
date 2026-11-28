# Nikon Z6 timelapse system

Raspberry Pi capture and transfer service for a tethered Nikon Z6. The Pi uses
`gphoto2` with the physical shutter and `--keep`, stages files locally, then
retries an atomic copy to `/mnt/nikon-nas` (NFS mounted from the server at
`/export/nikon-z6`). A GPIO17 active-high relay pulse (180 ms) is available
for the parked shot macro.

## Layout

- `pi/capture.py` capture, staging, and retryable transfer service
- `pi/dashboard.py` minimal local status page
- `pi/systemd/` service units
- `klipper/nikon_timelapse.cfg` macros for a parked shot
- `checks/rehearsal.sh` dependency-free dry-run rehearsal

## Deployment

Install `gphoto2`, Python 3, and `python3-gpiozero` on the Pi. Mount the NFS
share at `/mnt/nikon-nas`, copy this repository to `/opt/nikon-timelapse`, and
install the units from `pi/systemd`. The camera connects over USB. Ethernet or
Wi-Fi is supported by normal NFS networking. Set `NIKON_DESTINATION` when the
server path differs.

```sh
sudo install -d /opt/nikon-timelapse
sudo cp -a . /opt/nikon-timelapse/
sudo cp pi/systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now nikon-capture.service nikon-dashboard.service
```


## Current hardware wiring

For the ARCELI relay, connect Pi physical pin 1 to VCC, pin 6 to GND, and GPIO17 on physical pin 11 to IN. For the PC817 board, connect GPIO17 to IN+, Pi ground to IN-, and use the isolated OUT and output GND terminals for the Nikon shutter pair after bench testing. Leave PC817 VCC unused in the isolated contact configuration.

The Pi 4 is the capture computer. The server only exports `/export/nikon-z6` over NFS. The deployed hostname is `pi-host.local` when mDNS is available.

## Release checks

```sh
cd /opt/nikon-timelapse
bash checks/rehearsal.sh
python3 -m py_compile pi/capture.py pi/relay.py pi/dashboard.py
```

The optional C3 firmware is own-source and independent of the earlier configurator. The Pi implementation is the supported capture path.

Review [`docs/deployment-handover.md`](docs/deployment-handover.md) before replacing an existing camera process.

## Deployment verification

The new package is installed on the live Pi at `/opt/nikon-timelapse`. Remote Python and shell checks passed. The active camera process remains `/opt/legacy-capture/bin/capture.sh` with its Nikon USB process and PID unchanged. The new systemd definitions are loaded for the next planned capture handover. The new status dashboard is active on port 8080. The existing armed relay process remains in service until a print-safe handover window.

The refreshed SolidCraft export package is under `enclosure-solidcraft/`. It contains ARCELI and PC817 base and lid STLs plus a verified native SolidCraft mesh and [export notes](enclosure-solidcraft/EXPORT_NOTES.md). SolidCraft opened the source and exposed the expected bodies. The native export was recovered from SolidCraft's literal-path output and copied into this package.
