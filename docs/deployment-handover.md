# Deployment handover

This procedure replaces the existing gphoto2 process with the new capture
service during one approved maintenance window. It keeps the camera card
untouched and prevents two gphoto2 processes from sharing the USB session.

## Before the window

Run these commands while the current capture service remains active.

```sh
systemctl is-active nikon-capture.service
systemctl show nikon-capture.service -p MainPID -p ExecStart
ps -eo pid,ppid,user,etime,args | grep -E 'gphoto2|capture' | grep -v grep
findmnt -rn -M /mnt/nikon-nas -o SOURCE,TARGET,FSTYPE,OPTIONS
find /mnt/nikon-nas -maxdepth 1 -type f | wc -l
ls -lt /mnt/nikon-nas | head
```

Confirm the printer is idle, no exposure is in progress, and the operator has
accepted the short capture gap. Check that the NFS `SOURCE` exactly matches
`NIKON_EXPECTED_SOURCE` in `/etc/default/nikon-timelapse`.

Prepare the new files without starting anything.

```sh
sudo install -d -o pi -g pi /var/lib/nikon-timelapse/staging
sudo install -d -o pi -g pi /var/lib/nikon-timelapse
sudo install -m 0644 /opt/nikon-timelapse/deploy/nikon-timelapse.env.example /etc/default/nikon-timelapse
sudoedit /etc/default/nikon-timelapse
sudo install -m 0644 /opt/nikon-timelapse/deploy/nikon-relay.env.example /etc/default/nikon-relay
sudoedit /etc/default/nikon-relay
sudo install -m 0644 /opt/nikon-timelapse/pi/systemd/nikon-capture.service /etc/systemd/system/nikon-capture.service
sudo install -m 0644 /opt/nikon-timelapse/pi/systemd/nikon-relay.service /etc/systemd/system/nikon-relay.service
sudo install -m 0644 /opt/nikon-timelapse/pi/systemd/nikon-dashboard.service /etc/systemd/system/nikon-dashboard.service
sudo systemctl daemon-reload
```

Do not enable or start the new capture unit before the window. The relay must
remain `dry-run` until its wiring has been tested.

## Handover window

Save the current unit for rollback, then stop it once.

```sh
sudo cp -a /etc/systemd/system/nikon-capture.service /etc/systemd/system/nikon-capture.service.before-nikon-timelapse
sudo systemctl stop nikon-capture.service
systemctl is-active nikon-capture.service || true
pgrep -a gphoto2 || true
```

Do not continue if gphoto2 is still running. Release the camera USB session
before starting the replacement.

```sh
sudo systemctl start nikon-capture.service
systemctl is-active nikon-capture.service
systemctl show nikon-capture.service -p MainPID -p ExecStart
pgrep -a gphoto2
journalctl -u nikon-capture.service -n 80 --no-pager
```

The new process should show `--keep`, `--capture-tethered`, and a filename
under `NIKON_STAGE`. Take one operator-approved test exposure. Confirm that the
new file first appears in the staging directory and then appears at the NAS.
The service removes a staged file only after the atomic NAS promotion succeeds.

```sh
find /var/lib/nikon-timelapse/staging -maxdepth 1 -type f -ls
ls -lt /mnt/nikon-nas | head
```

Keep the camera originals on the card and retain the pre-handover unit backup
until the test exposure and transfer are confirmed.

## Rollback

Use rollback only if the replacement fails during the maintenance window.

```sh
sudo systemctl stop nikon-capture.service
pgrep -a gphoto2 || true
sudo cp -a /etc/systemd/system/nikon-capture.service.before-nikon-timelapse /etc/systemd/system/nikon-capture.service
sudo systemctl daemon-reload
sudo systemctl start nikon-capture.service
systemctl is-active nikon-capture.service
```

Do not run the old and new capture commands together.

## Independent relay and dashboard checks

These checks do not stop the capture unit.

```sh
systemctl is-enabled nikon-relay.service nikon-dashboard.service
systemctl is-active nikon-relay.service nikon-dashboard.service
curl --fail http://127.0.0.1:8080/
journalctl -u nikon-relay.service -n 40 --no-pager
```

The relay registers `nikon_timelapse_shot` with Moonraker. Leave
`NIKON_RELAY_MODE=dry-run` until the relay wiring is verified, then change it to
`armed` in `/etc/default/nikon-relay` during a separate approved hardware test.
