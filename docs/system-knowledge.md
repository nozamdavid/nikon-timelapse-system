# Nikon Z6 timelapse system knowledge base

## Current working architecture

The Nikon Z6 uses a stripped DC2 cable. The two shutter wires connect to the normally open contact pair of a relay. The third cable wire remains insulated. The Raspberry Pi 4 is the shutter controller and the gPhoto2 host. The camera connects to the Pi by USB. The Pi reaches the storage server over Ethernet when available and Wi-Fi as fallback.

The Pi runs gPhoto2 with `--capture-tethered`, `--keep`, and the camera target set to the memory card. The physical camera shutter is the capture trigger. Downloaded files are staged locally, then copied to the mounted NFS export `/mnt/nikon-nas`. The current server destination is `/export/nikon-z6`. The import process keeps camera originals and uses content hashes for deduplication.

The proven GPIO path is Raspberry Pi GPIO17 on physical pin 11, active high, with an ARCELI 3 V relay powered by 3V3 physical pin 1 and ground physical pin 6. The pulse is approximately 180 ms. COM and NO are tested open at boot and idle, then closed briefly during a pulse before the camera is attached.

The silent replacement candidate is a PC817/EL817 optocoupler board. Its input is `IN+` and `IN-`. Its transistor output is `OUT` and output `GND`. `VCC` is used only when the output is being used as a pulled-up logic signal. For the Nikon isolated contact path, the module must be tested as a polarized transistor switch with the Nikon disconnected first. A PhotoMOS relay remains the cleaner symmetric contact-switch option.

## Smooth parked shots

Klipper invokes a Moonraker remote method named `nikon_timelapse_shot`. The Pi registers that method and pulses GPIO17. The print macro waits for queued moves with `M400`, fires the remote method, and dwells at the park point with `G4 P2000`. A park macro saves the print state, retracts 1.5 mm when requested, lifts 2 mm, moves at `F12000`, fires the shutter, returns in XY at clearance height, lowers Z, primes, and restores the saved state. Use `RETRACT=0` when the slicer already owns the retract and prime.

Stringing during the outbound move was observed at 220 C PLA. The sliced U1 G-code already included a wipe and approximately 1.5 mm retraction before the custom park macro added another 1.5 mm. Troubleshooting variables include using one retraction owner, reducing temperature by 5 to 10 C, shortening the park path, reducing the lift when clearance permits, and reducing the dwell after verifying exposure timing.

## Camera and NAS workflow

The original Z6 is supported by libgphoto2. The physical-shutter tether path must be tested on the exact camera firmware. Keep `--keep` enabled. A USB disconnect requires stopping or restarting the capture service after reconnecting. Photos taken while disconnected remain on the card and can be backfilled later.

The Raspberry Pi image uses cloud-init for first boot. It supports Ethernet and the `WIFI_NETWORK` Wi-Fi network with the configured passphrase. The local hostname is `pi-host.local` when mDNS is available on the active interface. The server runs the NFS export and does not need to run gPhoto2.

## Prior ESP32-C3 work

The earlier C3 setup used MicroPython, WebREPL, a serial configurator, and a relay listener. That implementation is retained only as historical context. This project owns its optional firmware source and uses the C3 only as an alternative relay controller. The Raspberry Pi implementation is the current working system.

## Validation record

The Z6 card contained 9,151 JPG photos. The completed import placed 3,807 newly imported photos dated before 2026-11-09 in `Donostia`, placed 3,041 newer photos in the regular import folder, and recognized 2,303 exact duplicates already archived. The card inventory matched before and after. SHA-256 verification passed. The normal Pi capture service was restored after the import.
