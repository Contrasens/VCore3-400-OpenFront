# Spoolman

Spoolman runs on the printer's Raspberry Pi, at `http://<printer-ip>:7912` (`<printer-ip>` is the Pi's fixed LAN address). Moonraker connects to it locally (`[spoolman]` section in [moonraker.conf](../printer_data/ratos_2_1_config/moonraker.conf)), so Mainsail shows the Spoolman panel and filament usage is booked to the active spool.

`spoolman.db` in this folder is a backup of the Spoolman database (SQLite).

## Why it is installed this way
* Spoolman 0.27 needs Python 3.10 or newer, and RatOS v2.1 (Bullseye) only has Python 3.9. The system Python must stay at 3.9, because Klipper, Moonraker and the RatOS extensions run on it. So Spoolman gets its own Python 3.10, installed with [uv](https://github.com/astral-sh/uv) into the home folder, and nothing else uses it.
* The Pi runs a 64-bit kernel with a 32-bit (armhf) userland. Without `linux32` in front, Python and pip believe they run on aarch64 and install 64-bit packages that cannot load.
* `uvloop` and `httptools` are not installed: Spoolman's requirements skip them on 32-bit ARM. Spoolman is a bit slower without them, which does not matter for a single user.

## Installation
Run as user `pi` on the Pi, with the printer idle.

### 1. uv and Python 3.10
```sh
mkdir -p ~/.local/bin && cd /tmp
curl -sSL -o uv.tgz https://github.com/astral-sh/uv/releases/latest/download/uv-armv7-unknown-linux-gnueabihf.tar.gz
tar xzf uv.tgz && cp uv-armv7-unknown-linux-gnueabihf/uv uv-armv7-unknown-linux-gnueabihf/uvx ~/.local/bin/
~/.local/bin/uv python install cpython-3.10.22-linux-armv7-gnueabihf
```

### 2. Spoolman release
The version is pinned, so that a later release needing a newer Python does not break the installation.
```sh
mkdir -p /tmp/spoolman && cd /tmp/spoolman
curl -sSL -o spoolman.zip https://github.com/Donkie/Spoolman/releases/download/v0.27.0/spoolman.zip
unzip -q spoolman.zip
mkdir -p ~/spoolman27
cp -r alembic.ini client client_v2 migrations pyproject.toml release_info.json requirements.txt scripts spoolman ~/spoolman27/
printf 'SPOOLMAN_HOST=0.0.0.0\nSPOOLMAN_PORT=7912\n' > ~/spoolman27/.env
```

### 3. Python environment
Some packages are compiled on the Pi, which takes 10–20 minutes.
```sh
PY=$(linux32 ~/.local/bin/uv python find 3.10)
linux32 $PY -m venv ~/spoolman27-env
linux32 ~/spoolman27-env/bin/python -m pip install --upgrade pip
linux32 ~/spoolman27-env/bin/pip install -r ~/spoolman27/requirements.txt
```

### 4. Start script
The virtual environment goes into `PATH` because Spoolman calls `alembic` from there to migrate the database.
```sh
cat > ~/spoolman27/start-pi.sh <<'EOF'
#!/bin/bash
# Spoolman on Python 3.10 (uv, armv7). linux32 makes Python see the real 32-bit architecture.
cd /home/pi/spoolman27
export PATH=/home/pi/spoolman27-env/bin:$PATH
set -o allexport; source .env; set +o allexport
exec linux32 /home/pi/spoolman27-env/bin/python -m uvicorn spoolman.main:app --host $SPOOLMAN_HOST --port $SPOOLMAN_PORT
EOF
chmod +x ~/spoolman27/start-pi.sh
```

### 5. Service
```sh
sudo tee /etc/systemd/system/Spoolman.service > /dev/null <<'EOF'
[Unit]
Description=Spoolman

[Service]
Type=simple
ExecStart=/home/pi/spoolman27/start-pi.sh
WorkingDirectory=/home/pi/spoolman27
User=pi
Restart=always

[Install]
WantedBy=default.target
EOF
sudo systemctl daemon-reload
```

### 6. Restore the database and start Spoolman
From the repository folder on the PC:
```sh
ssh ratos "mkdir -p ~/.local/share/spoolman"
scp spoolman/spoolman.db ratos:~/.local/share/spoolman/spoolman.db
ssh -t ratos "sudo systemctl enable --now Spoolman"
```
On the first start, Spoolman migrates the database to its own version if needed. After about a minute, the web interface is at `http://<printer-ip>:7912`.

### 7. Moonraker
The `moonraker.conf` from this repository already contains:
```
[spoolman]
server: http://127.0.0.1:7912
sync_rate: 5
```
Restart Moonraker after copying it: `sudo systemctl restart moonraker`.

## Backup
To update `spoolman.db` in this folder, run from the repository folder on the PC:
```sh
ssh ratos "curl -s -X POST localhost:7912/api/v1/backup"
scp ratos:~/.local/share/spoolman/backups/spoolman.db spoolman/spoolman.db
```
The first command makes Spoolman write a consistent copy of the live database to its `backups` folder. Copying the live `spoolman.db` directly could catch it in the middle of a write.

## Updating Spoolman
Moonraker's update manager does not update Spoolman. To install a newer release, repeat steps 2–4 with a new folder and environment, point `ExecStart` and `WorkingDirectory` in the service to them, and restart the service. If the new release needs a newer Python, install it with uv the same way as in step 1. Make a backup first, because the database is migrated on the first start, and keep the old folder until the new version works.
