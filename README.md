# ESP32 OTA Firmware Server

A simple Python HTTP server for serving ESP32 firmware updates via OTA (Over-The-Air).

## Prerequisites

- Python 3.6+ (should be installed by ESP-IDF)
- Compiled firmware binaries in the builds directory:
  - `builds/master/r33-master.bin`
  - `builds/slave/r33-slave.bin`

## Setup

1. **Copy compiled binaries to the builds directory:**
   ```bash
   cp r33-master/build/r33-master.bin builds/master/
   cp r33-slave/build/r33-slave.bin builds/slave/
   ```
   or create symbolic links to the master/slave .bins. this works and you do 
   not have to remember to copy the files everytime

2. **Make the server script executable (Linux/macOS):**
   ```bash
   chmod +x firmware_server.py
   ```

## Running the Server

### On Windows (PowerShell):
```powershell
python firmware_server.py
```

Or specify a custom port:
```powershell
python firmware_server.py 9000
```

### On Linux/macOS:
```bash
python3 firmware_server.py
```

Or with a custom port:
```bash
python3 firmware_server.py 9000
```

The server will start and display:
- The port it's listening on (default: 8000)
- Available endpoints
- Your laptop's IP address to use

## Finding Your Laptop's IP Address

### Windows (PowerShell):
```powershell
ipconfig
```
Look for "IPv4 Address" under your active network connection (usually under Ethernet or Wi-Fi).
Example: `192.168.1.100`

### Linux/macOS:
```bash
ifconfig
# or
ip addr
```
Look for "inet" address under your active interface.

## Configuring Your ESP32

In the web UI on your ESP32 device:

1. Go to the **Updates** tab
2. Enter the update server URL: `http://<your_laptop_ip>:8000`
   - Replace `<your_laptop_ip>` with your actual laptop IP (e.g., `http://192.168.1.100:8000`)
3. Click **Check for Updates** to fetch the metadata
4. Click **Update Now** to download and install the firmware

## Server Endpoints

- **GET `/metadata.json`** - Returns firmware version metadata
  ```json
  {
    "latest_version": "1.0.1",
    "versions": {
      "r33-master": { "latest": "1.0.1", "url": "...", "size": ... },
      "r33-slave": { "latest": "1.0.1", "url": "...", "size": ... }
    }
  }
  ```

- **GET `/master/r33-master.bin`** - Master firmware binary
- **GET `/slave/r33-slave.bin`** - Slave firmware binary

## Troubleshooting

### Port Already in Use
If you see "Address already in use", try a different port:
```bash
python firmware_server.py 8001
```

### Cannot Connect from ESP32
1. Verify the ESP32 is on the same network as your laptop
2. Check your laptop's firewall allows port 8000 (or your custom port)
3. Try pinging from your laptop to verify network connectivity
4. Use your laptop's IP address, not `localhost` or `127.0.0.1`

### File Not Found (404)
Make sure the firmware binaries are in the correct location:
- `builds/master/r33-master.bin` 
- `builds/slave/r33-slave.bin`

Create the directories if needed:
```bash
mkdir -p builds/master
mkdir -p builds/slave
```

## Stopping the Server

Press `Ctrl+C` in the terminal.

## Performance Notes

- Firmware files are typically 1-3 MB
- Transfer speed depends on your WiFi connection
- OTA updates on ESP32 are typically complete in 30-60 seconds
- The device will reboot automatically after a successful update
