# VCore3.0 400mm OpenFront

This is my take at the VCore-3 3D printer from RatRig.

It contains several mods already, the basis is the 400mm VCore-3 from RatRig [https://www.ratrig.com/3d-printing-cnc/3d-printer-kits/all-3d-printer-kits/v-core3configurable.html](https://www.ratrig.com/3d-printing-cnc/3d-printer-kits/all-3d-printer-kits/v-core3configurable.html). The mods I decided to build are: 

* OpenFront Mod: [https://www.thingiverse.com/thing:5140728](https://www.thingiverse.com/thing:5140728)
* Various smaller mods from users of the RatRig community (many thanks to everybody making this great 3D printer an even better one!):
  * [RatRig V-Core 3 Bed Arms heat-set insert mod](https://www.prusaprinters.org/prints/145226-ratrig-v-core-3-bed-arms-heat-set-insert-mod)
  * [RatRig V-Core 3 reinforced and sealed rear motor mount](https://www.printables.com/model/158467-ratrig-v-core-3-reinforced-and-sealed-rear-motor-m)
  * Stronger Pillow Blocks
  * [LGX Lite Fast-Swap-Rigid Gold Series EVA mod](https://www.thingiverse.com/thing:5207408)
  * [Gold Series Rat Rig V-Core 3, XY joiners with clamping mod](https://www.thingiverse.com/thing:4947482)
* ...and my own mods:
  * [My Enclosure](https://www.printables.com/model/270834-enclosure-for-my-ratrig-v-core3-400mm-openfront)
  * [Magnetic holder for PC/Acrylic panels](https://www.printables.com/model/229334-magnetic-holder-for-pcacrylic-panels)
  * [DIN Rail Endcaps for M6x12 Cap Screws](https://www.printables.com/model/152627-din-rail-endcaps-for-m6x12-cap-screws)
  * [DIN Rail Adapter for Meanwell RS-25-5](https://www.printables.com/model/152624-din-rail-adapter-for-meanwell-rs-25-5)
  * [DIN Rail Adapter for Meanwell LRS-200-24 for V-Core3 400](https://www.printables.com/model/152620-din-rail-adapter-for-meanwell-lrs-200-24-for-v-cor)
  * [Fastener for Igus Chain on VCore3](https://www.printables.com/model/145317-fastener-for-igus-chain-on-vcore3)

## How it looks
![Enclosure](pics/enclosure_right.png)
![Enclosure](pics/enclosure_left.png)
![Back View](pics/back.png)
Here is the wiring diagram I will be using. **If you decide to use it, please acknowledge that you are doing this on your own risk!**
![Wiring](wiring/VCore3_wiring.drawio.png)

## Printhead
![Printhead](pics/printhead.png)

## BOM
Here is my Bill of Material (BOM): [GoogleDrive](https://docs.google.com/spreadsheets/d/1t07DfJ-j9_pQZ918qX5IQbVI45c6goUu2t6Ui3eUhBY/edit?usp=sharing)

## Software setup from a clean RatOS install
What has to be done to get this printer running again after flashing a fresh RatOS image. Last checked against the running printer on 2026-10-02.

Below, `<printer-ip>` stands for the fixed LAN address of the RatOS Pi, and `<camera-ip>` for the address of the Pi Zero with the camera.

### What runs where
| Part | Details |
|---|---|
| Host | Raspberry Pi 4, RatOS v2.1.0-RC1 (Raspbian 11 Bullseye): 64-bit kernel, but 32-bit (armhf) userland |
| Network | Onboard WiFi, fixed IP `<printer-ip>`, hostname `RatOS` |
| Mainboard | BTT Octopus Pro 446, USB |
| Toolboard | BTT EBB36 v1.2, CAN bus at 500 kbit/s through a USB-CAN adapter (`can0`) |
| Selected in the RatOS configurator | Rat Rig V-Core 3 400, Orbiter 2, Phaetus Rapido HF, Euclid probe |
| Display | 1280×800 HDMI touchscreen (eGalax USB touch) showing Mainsail in Chromium; KlipperScreen is disabled |
| Spoolman | 0.27 on the same Pi (port 7912), with its own Python 3.10 |
| Camera | ZeroCam on a separate Pi Zero (`<camera-ip>`), streamed by camera-streamer |

### 1. RatOS and network
1. Flash the RatOS v2.1 image and set up WiFi as described in the [RatOS installation guide](https://os.ratrig.com/docs/installation).
2. In the router, reserve a fixed IP address for the Pi (`<printer-ip>`) and delete old, inactive `ratos` entries. A stale entry makes `ratos.local` sometimes resolve to an address where nothing answers.
3. Use Ethernet if possible. On WiFi the Pi was occasionally unreachable for about 30 seconds, without any trace in its logs, and uploads from the slicer failed during that time.

### 2. Raspberry Pi basics

Good to know about this image:
* **Never replace or upgrade the system `python3` (3.9).** Klipper, Moonraker, KlipperScreen and the RatOS extensions (Beacon, linear movement analysis, timelapse) run in virtual environments built on it. Software that needs a newer Python gets its own interpreter (see Spoolman below).
* Because of the 64-bit kernel, `pip` can install 64-bit (aarch64) packages that the 32-bit Python cannot load. When installing Python packages by hand, put `linux32` in front of the command.
* VS Code Remote-SSH does not work, because there is no VS Code server for 32-bit ARM. The SSH FS extension works for editing files on the Pi.

### 3. RatOS configurator and firmware
Open the configurator at `http://<printer-ip>/configure` and select Rat Rig V-Core 3 400, BTT Octopus Pro 446, BTT EBB36 v1.2, Orbiter 2, Phaetus Rapido HF and the Euclid probe. Let it flash the Octopus Pro over USB.

The EBB36 is connected over CAN, not USB, so RatOS does not flash it. Build its firmware on the Pi with `cd ~/klipper && make clean && make menuconfig`:

| Option | Value |
|---|---|
| Enable extra low-level configuration options | yes |
| Micro-controller Architecture | STMicroelectronics STM32 |
| Processor model | STM32G0B1 |
| Bootloader offset | No bootloader |
| Clock Reference | 8 MHz crystal |
| Communication interface | CAN bus (on PB0/PB1) |
| CAN bus speed | 500000 |

These are the RatOS settings for this board, with the interface switched from USB to CAN. Connect the EBB36 by USB-C, put it into DFU mode (hold BOOT, press RESET, release BOOT) and flash it:
```sh
make && make flash FLASH_DEVICE=0483:df11
```
Then unplug the USB cable. Klipper finds the board by its CAN UUID (`2263dd046341`, set in `printer.cfg`). The UUID is derived from the chip, so it does not change when reflashing. To read it, stop Klipper and run `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.

If Klipper complains about the toolboard firmware version after a Klipper update, reflash the EBB36 the same way.

### 4. CAN interface
Create `/etc/network/interfaces.d/can0` on the Pi. The bitrate must match the EBB36 firmware:
```
auto can0
iface can0 can static
   bitrate 500000
   up ifconfig $IFACE txqueuelen 1024
```
The USB-CAN adapter shows up in `lsusb` as `1d50:606f Geschwister Schneider CAN adapter`. After a reboot, `ip -details link show can0` must show `state UP` and `bitrate 500000`.

### 5. Klipper and Moonraker configuration
Copy the configuration from [printer_data/ratos_2_1_config](printer_data/ratos_2_1_config) to the Pi (from the repository folder on the PC) and restart both services:
```sh
cd printer_data/ratos_2_1_config
scp printer.cfg RatOS_modified.cfg moonraker.conf ratos:~/printer_data/config/
ssh -t ratos "sudo systemctl restart moonraker klipper"
```
* `printer.cfg` includes `RatOS_modified.cfg` instead of the generated `RatOS.cfg`. It also holds the extra hardware (chamber PTC heater, electronics fans, filament sensor, lights, emergency button, RatPack filter) and the calibration values (PID, Z offset, input shaper).
* `RatOS_modified.cfg` is the `RatOS.cfg` generated in September 2024, with these changes: EBB36 over CAN instead of USB, part cooling fan pin not inverted, controller fan on PD12 disabled (the electronics fans are controlled from `printer.cfg`), `restart_method: command` for the Octopus, and firmware retraction disabled (retraction is set per filament in the slicer).
* `moonraker.conf` connects Moonraker to the local Spoolman (`127.0.0.1:7912`).

The configurator keeps writing its changes to `RatOS.cfg`, which is no longer included. After a RatOS update, compare it with `RatOS_modified.cfg` and carry relevant changes over by hand.

If the nozzle or the probe changed, check the Z offset with `PROBE_CALIBRATE`.

Optional: crowsnest on this Pi looks for a camera that is not connected (the camera is on the Pi Zero) and fails at every boot. Disable it with `sudo systemctl disable --now crowsnest`.

### 6. Mainsail on the touchscreen
The touchscreen shows Mainsail in Chromium instead of KlipperScreen, with the KMS video driver and GPU acceleration forced on in Chromium. Steps: [Display_Mainsail_instead_of_KlipperScreen.md](Display_Mainsail_instead_of_KlipperScreen.md).

### 7. Spoolman
Spoolman 0.27 runs on the same Pi with its own Python 3.10. Installation, database restore and backup: [spoolman/README.md](spoolman/README.md).

### 8. Webcam
The camera is not connected to this Pi. In Mainsail (*Settings → Webcams*), add:

| Setting | Value |
|---|---|
| Name | Raspi Cam |
| Service | WebRTC (camera-streamer) |
| Stream URL | `http://<camera-ip>:8080/webrtc` |
| Snapshot URL | `http://<camera-ip>:8080/snapshot` |
| Target FPS | 15 |

Hide the webcam on the touchscreen's dashboard: decoding the stream takes about one full CPU core on the Pi 4. Mainsail saves this per browser, so the webcam stays visible on the PC.

### 9. Slicer
The slicer profiles are in [Slicer_Profiles](Slicer_Profiles). The physical printer's host in the slicer is `http://<printer-ip>`. RatOS accepts any slicer version because `printer.cfg` sets `allow_unsupported_slicer_versions: True`.

### Final check
* Mainsail shows Klipper as ready, with `toolboard_t0` connected and no configuration warnings.
* The Spoolman panel in Mainsail lists the spools.
* With Mainsail on the touchscreen and the webcam hidden, the Pi's CPU load is around 5–15%.

## Contact
* [Discord](https://discord.com) user: [Dinu#6139](http://discordapp.com/users/704373657648234526)
