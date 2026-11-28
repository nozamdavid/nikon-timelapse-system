# Deployment handover

The live camera session is production. The recorded live state is the original
`nikon-capture.service` running `/opt/legacy-capture/bin/capture.sh` with gphoto2
PID_RECORDED_AT_HANDOVER. The replacement package is installed under `/opt/nikon-timelapse`.

## Read-only comparison

Run these commands on the Pi before scheduling a handover window.

```sh
systemctl cat nikon-capture.service
systemctl show nikon-capture.service -p ActiveState -p SubState -p MainPID -p ExecStart
ps -eo pid,ppid,user,etime,args | grep -E 'gphoto2|capture' | grep -v grep
diff -u /etc/systemd/system/nikon-capture.service /opt/nikon-timelapse/pi/systemd/nikon-capture.service
findmnt -rn -M /mnt/nikon-nas -o SOURCE,TARGET,FSTYPE,OPTIONS
```

The expected mount source is `STORAGE_HOST:/export/nikon-z6`. Confirm the
replacement unit points at `/opt/nikon-timelapse/pi/capture.py`, uses the local
staging path, and has the expected destination and mount source.

## Safe handover window

Do not run the stop or restart commands while a print or camera session is in
progress. Before the window, record the old service state, gphoto2 PID, camera
card file count, and the latest NAS file. Keep the old process running until
the camera is idle and the operator has accepted a brief capture pause.

```sh
systemctl is-active nikon-capture.service
systemctl show nikon-capture.service -p MainPID
find /mnt/nikon-nas -maxdepth 1 -type f | wc -l
ls -lt /mnt/nikon-nas | head
```

During the approved window, stop the old unit once, install the staged package
and unit, reload systemd, then start the replacement.

```sh
sudo systemctl stop nikon-capture.service
sudo install -m 0644 /opt/nikon-timelapse/pi/systemd/nikon-capture.service /etc/systemd/system/nikon-capture.service
sudo systemctl daemon-reload
sudo systemctl start nikon-capture.service
systemctl is-active nikon-capture.service
systemctl show nikon-capture.service -p MainPID -p ExecStart
```

Check the replacement logs and staging directory before declaring the handover
complete. Keep the old camera originals on the card and retain the old package
until at least one replacement capture has reached the NAS.

```sh
journalctl -u nikon-capture.service -n 80 --no-pager
find /home/pi/.local/share/nikon-timelapse/staging -maxdepth 1 -type f -ls
```

## Relay and dashboard verification

These checks do not touch the capture service.

```sh
systemctl is-enabled nikon-relay.service nikon-dashboard.service
systemctl is-active nikon-relay.service nikon-dashboard.service
systemctl show nikon-relay.service nikon-dashboard.service -p ExecStart -p MainPID
curl --fail http://127.0.0.1:8080/
journalctl -u nikon-relay.service -n 40 --no-pager
```

The checked-in relay unit defaults to the existing `armed` macro mode and can
be overridden through `/etc/default/nikon-relay`. The Klipper macro calls
`nikon_timelapse_shot`, which the relay service registers with Moonraker. The
current armed relay process was left running during the package handover.
