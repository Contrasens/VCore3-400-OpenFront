# How to switch from using KlipperScreen to Mainsail on the HDMI output of the Raspberry Pi?

The touchscreen attached to the Raspberry Pi shows Mainsail in Chromium (kiosk mode) instead of KlipperScreen. The steps are based on [Kiosk Modus auf Touchscreen am Raspberry Pi mit automatischer Anmeldung im Browser](https://smarthomeyourself.de/wiki/raspberrypi/kiosk-modus-auf-touchscreen-am-raspberry-pi-mit-automatischer-anmeldung-im-browser) (German), adapted to this printer.

Tested on RatOS v2.1.0-RC1 (Raspbian 11 Bullseye) on a Raspberry Pi 4, with a 1280×800 HDMI touchscreen (eGalax USB touch, works without extra drivers).

## Stop and disable KlipperScreen
```
sudo systemctl disable --now KlipperScreen
```

## Raspi Setup
```
sudo raspi-config
```
* *Display Options → Underscan → No*: disables overscan compensation (`/boot/config.txt` then contains `disable_overscan=1`)
* *System Options → Boot / Auto Login → Console Autologin*

## Install Necessary Packets
```
sudo apt update
sudo apt install --no-install-recommends xserver-xorg x11-xserver-utils xinit openbox chromium-browser
```

## Configure Autostart
```
sudo nano /etc/xdg/openbox/autostart
```
Add the following at the end of the file (when finished, close & save with Ctrl+X):
```
xset -dpms            # turn off display power management system
xset s noblank        # turn off screen blanking
xset s off            # turn off screen saver

# Remove exit errors from the config files that could trigger a warning
sed -i 's/"exited_cleanly":false/"exited_cleanly":true/' ~/.config/chromium/'Local State'
sed -i 's/"exited_cleanly":false/"exited_cleanly":true/; s/"exit_type":"[^"]\+"/"exit_type":"Normal"/' ~/.config/chromium/Default/Preferences

# Run Chromium in kiosk mode, with GPU acceleration forced on
chromium-browser --ignore-gpu-blocklist --enable-gpu-rasterization --noerrdialogs --check-for-update-interval=31536000 --disable-infobars --kiosk $KIOSK_URL &
```
`--ignore-gpu-blocklist --enable-gpu-rasterization` make Chromium use the GPU on the Pi. Without them the CPU load is several times higher (see CPU load below).

## Set the Home Address to be opened in the Browser
```
sudo nano /etc/xdg/openbox/environment
```
Add the following:
```
export KIOSK_URL=http://127.0.0.1
```

## Start xserver (without showing the cursor)
```
nano ~/.bash_profile
```
Add the following:
```
[[ -z $DISPLAY && $XDG_VTNR -eq 1 ]] && startx -- -nocursor
```

## Use the full KMS video driver
```
sudo nano /boot/config.txt
```
The `[pi4]` section should look like this (replace `vc4-fkms-v3d` if it is there):
```
[pi4]
gpu_mem=256
dtoverlay=vc4-kms-v3d
```

Reboot, and enjoy!
```
sudo reboot
```

## CPU load
Measured on the Pi 4 with the printer idle and Mainsail on the touchscreen, webcam hidden, over about one minute each:

| Setup | Total CPU load |
|---|---|
| `vc4-fkms-v3d`, Chromium without GPU flags | 23–56% |
| `vc4-kms-v3d`, Chromium without GPU flags | 25–40% |
| `vc4-kms-v3d`, Chromium with GPU flags (this guide) | 3–15% |

* Showing the WebRTC webcam stream on the touchscreen costs about one more full CPU core. Hide the webcam on the dashboard in this browser; Mainsail saves this per browser, so the PC still shows it.
* Firefox ESR, Epiphany or Surf are no lighter for Mainsail here. On the Pi, only Chromium uses the GPU.

## Not needed: automatic login into Mainsail
The original guide types a username and password into the browser with `xdotool`, from a script started at the end of the Openbox autostart. Mainsail on RatOS has no login (Moonraker trusts the local network, see `trusted_clients` in `moonraker.conf`), so this step and `xdotool` are not needed.
