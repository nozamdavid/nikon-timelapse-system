# Nikon Z6 timelapse storage and web management

## Getting photos from the original Nikon Z6 to the NAS

These routes are documented for the original Z6 or supported in the cited software. Each needs a practical check with the existing DC2 relay and the chosen NAS.

| Route | Verified model-specific facts | Assessment and checks still needed |
|---|---|---|
| **WT-7 → FTP/SFTP server, Auto Send** | Nikon added original Z6 support in WT-7 firmware 1.3. The WT-7 profile supports FTP and SFTP, and **Auto Send** uploads new photos as they are taken. | The documented direct camera-to-NAS route if the NAS can receive uploads over FTP or SFTP. The WT-7 can use Wi-Fi or Ethernet. Test SFTP compatibility and sustained shooting. Set **Delete After Send** to **No** to retain card originals. Nikon warns that a standby timeout can interrupt WT-7 uploads. |
| **Z6 built-in Wi-Fi → Mac → NAS** | The Z6’s **Connect to PC** pairs with Nikon Wireless Transmitter Utility. In infrastructure mode, the camera and computer communicate through the router. **Auto Send** uploads new photos after saving them to the memory card. | Use a local folder on the Mac as the inbox and sync it to the NAS. This is the first route to try with existing equipment. Keep **Delete After Send** set to **No**. Test standby, reconnect and whether uploads keep up with the intended shot interval. |
| **USB/PTP → gphoto2 or Nikon tether host** | Nikon documents USB image import from the Z 6 using NX Studio/Nikon Transfer 2. Upstream libgphoto2’s support list marks the Z 6 as capture-capable with live view; its NEWS records Z 6/Z 7 support in libgphoto2 2.5.21. The gphoto2 manual documents event-wait/download mode for transferring files as the camera adds them. Nikon NX Tether also lists the original Z 6 as supported and can download pictures to a computer. | A connected computer is required as a bridge. PTP event-driven download is a plausible fit for a separate wired shutter trigger, but test that a DC2-triggered exposure generates an event that the chosen host software downloads, and verify card retention and duplicate/retry behavior. Nikon identifies the MC-DC2 accessory terminal and USB Type-C connector separately, so the cables use separate ports; Nikon does not document this exact simultaneous DC2-plus-host workflow. Avoid running multiple camera-control/transfer programs against the same USB session. |
| **Batch ingest from card or USB** | Nikon documents card-reader import and USB transfer from the original Z6. | Leave the card in the camera during capture, then import with a compatible reader or Nikon Transfer 2/NX Studio. This also gives the gallery a way to recover missing frames after an interrupted transfer. |

The DC2 accessory terminal and USB-C port are separate. Before deploying any live transfer route, verify that a relay-fired exposure reaches the NAS and that the original remains on the camera card.

### Primary sources

- Nikon covers built-in Wi-Fi, WTU pairing, Auto Send and upload behavior in the [Z 7/Z 6 Network Guide](https://download.nikonimglib.com/archive3/wRzFz00ogPKw03JpkRH807KlFI92/Z7Z6NWG_%28En%2901.pdf).
- Nikon lists Z6 support and minimum camera firmware in the [WT-7 firmware notes](https://downloadcenter.nikonimglib.com/en/download/fw/378.html).
- Nikon documents FTP/SFTP profile setup, Auto Send and standby behavior in the [WT-7 manual](https://download.nikonimglib.com/archive5/OChFm00YRCIj05tQcVZ72fE8vQ82/WT-7UM_EU%28En%2902.pdf).
- Nikon lists the MC-DC2 accessory terminal and USB-C in the [Z 7/Z 6 accessories](https://onlinemanual.nikonimglib.com/z7_z6/en/14_technical_notes_03.html) and [specifications](https://onlinemanual.nikonimglib.com/z7_z6/en-nsg/14_technical_notes_06.html).
- Nikon documents USB and Wi-Fi transfer in [Connecting to Computers](https://onlinemanual.nikonimglib.com/z7_z6/en-nsg/10_connections_02.html) and lists original Z6 compatibility in the [NX Tether support notes](https://downloadcenter.nikonimglib.com/en/download/sw/278.html).
- libgphoto2 lists original Z6 support in its [camera list](https://github.com/gphoto/libgphoto2/wiki/List-of-cameras) and [release history](https://github.com/gphoto/libgphoto2/blob/master/NEWS). The [gphoto2 CLI manual](https://gphoto.sourceforge.io/doc/manual/ref-gphoto2-cli.html) describes tethering and downloading photos in response to camera events.

### Experimental wireless transfer without Nikon desktop software

AeroShutter ships a first-generation Z6 profile and advertises event-driven photo pulls over Nikon PTP/IP. Its documented workflow joins the camera’s own Wi-Fi network, so a Linux host would also need Ethernet or a second network interface to reach the NAS. Its current desktop interface is interactive. A receiver built from its protocol code is an option to investigate if both cable-free capture and unattended Linux operation become requirements. The Z6 profile alone does not establish reliable relay-triggered ingest. [AeroShutter source and connection guide](https://github.com/subhashraveendran/aero-shutter#connecting-to-the-camera)

## Dashboard and control placement

The Raspberry Pi hosts the local status dashboard and relay service. The Pi
registers a Moonraker remote method for parked shots, pulses the shutter relay,
and keeps photo transfer independent from print timing. The NAS stores staged
photo files after the capture service confirms the expected NFS mount.

The dashboard should remain local-only and expose service health, recent
triggers, transfer state, and the latest received frame without placing camera
credentials or relay control on a public endpoint.

## Suggested sequence

1. **Prove photo arrival without buying anything.** Pair the original Z6 with the Mac using Wireless Transmitter Utility in infrastructure mode, turn on Auto Send, and copy its local inbox to the NAS. First test normal shutter release, then the DC2 relay once the contact checks pass. Leave Delete After Send off. Confirm that each shot remains on the card and arrives in the expected format. Nikon’s Send File As setting can send JPEGs immediately while keeping the NEFs on the card for later import. Check reconnect after camera standby and after a network interruption. [Original Z6 Network Guide](https://download.nikonimglib.com/archive3/wRzFz00ogPKw03JpkRH807KlFI92/Z7Z6NWG_%28En%2901.pdf)
2. **Prove one complete print session.** Test a short Smooth print in dry-run and verify one request arrives after each intended park. Then bring in the already tested photo path, compare requests with actual received frames, check the final shot, and measure the longest arrival delays. Upload lag affects the gallery, while exposure completion determines the dwell.
3. **Make management usable before replacing hardware.** Keep the Pi dashboard local-only, qualify service restart behavior and a NAS outage, and verify that staged files retry cleanly before making this unattended.

For multi-hour runs, Nikon documents a separate EP-5B power connector and compatible AC adapter for this body. Do not plan on the original Z6’s USB charging adapter powering it while it shoots. [Nikon power accessories](https://onlinemanual.nikonimglib.com/z7_z6/en-nsg/14_technical_notes_03.html) · [Nikon USB charging behavior](https://onlinemanual.nikonimglib.com/z7_z6/en/03_first_steps_02.html)

No camera, relay, printer or NAS was available for an end-to-end test during this research. The exact NAS SFTP implementation, container support and USB access remain installation-specific.
