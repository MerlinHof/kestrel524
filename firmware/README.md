# Kestrel Ground Station // R01

A dedicated, local-first ESP32 ground computer separated from the aircraft CAD project. It hosts a responsive diagnostic dashboard, keeps a device archive, and presents editable hardware profiles plus offline waypoint drafts. It is not a flight controller and must not be used to command a flying aircraft.

## What is actually implemented

| Capability | R01 status |
|---|---|
| WPA2 Wi-Fi hotspot and captive portal | ESP-IDF AP, captive DNS and HTTP redirect. The device prints the SSID and generated per-device password to its USB serial console. |
| Configuration | Save a hardware profile locally and in NVS on the device; configure pins, bus addresses, GPS baud and calibration metadata. Duplicate and invalid GPIOs rejected. Restart to apply diagnostic bus settings. |
| Ground diagnostics | Read-only I²C discovery, INA219 bus/shunt register monitoring with a configured physical shunt value. The actual board and sensor are not yet tested. |
| Servo/ESC/GPS/IMU | Profile entries only. No actuation, active calibration, flight sensor drivers or automatic output tests. |
| Route | Local waypoint drafts; import JSON, CSV, GPX or KML, edit coordinates, export JSON, view a schematic. Not an airspace map. No mission transfer or execution. |
| Monitor | Live uptime, free heap and read-only INA219 data; device JSONL archive (15 s interval, bounded rotation); import/export and browser archive. Missing sensors are shown as missing, not simulated. |
| Offline app | HTTPS PWA with cached assets, local data and an explicit disconnected state. |

## Build on Mac or Linux

Install the [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/linux-macos-setup.html) command-line tools first. The initial reference target is the original ESP32 with at least 4 MB flash. Other ESP32 variants and board-specific pin availability are not verified. Do not attach any propulsion or control hardware to this ground-only image.

```sh
cd firmware
idf.py set-target esp32
idf.py build
idf.py flash monitor
```

On **first use only**, provision the empty archive partition: `idf.py storage-flash`. This intentionally overwrites that partition, so do not repeat it when updating firmware or if it contains records. Regular firmware flashing does not replace the archive partition. If storage cannot mount, the dashboard still works and archives can be kept in the browser.

On boot, read the unique AP SSID and password in the serial output. Connect to the hotspot and open **http://192.168.4.1/** if the device's captive window does not open automatically. Use a normal browser for persistent storage. The interface deliberately has no internet dependency while connected.

## Offline use and browser limitations

Open [Kestrel Ground Station](https://merlinhof.github.io/kestrel524/ground-station/) once over HTTPS with internet access; the service worker caches the app for subsequent offline visits. Add it to the home screen if supported. Offline profiles, plans and telemetry archives remain on that browser origin. No external API or map tiles are required.

An ordinary private-IP HTTP page is not a secure context, so service workers cannot reliably cache it, and captive-portal mini browsers may discard storage. The ESP's HTTP portal is a separate origin from the HTTPS offline app. Export archives and profiles on the ESP portal, then import those files into the offline app to retain them there. There is intentionally no cross-origin HTTP API access from the HTTPS app (browser local-network and mixed-content policies vary). A future same-origin trusted HTTPS setup could remove the manual transfer; this release does not pretend an HTTP service worker is possible. The device portal and offline web app use the exact same frontend files.

## Architecture and boundaries

- **Ground computer:** Wi-Fi, local HTTP API, configuration persistence, non-actuating diagnostics, bounded data logging.
- **Browser:** configuration UI, archive management, read-only monitoring, offline plan editor.
- **Flight controller:** separate, not implemented in R01. The ground computer has no control-output driver, launch logic, autonomous guidance, command or arming endpoints. A proven flight controller requires verified airframe/hardware behavior and validation; this is not flight-ready firmware. No untuned real-flight learning.

The project has no default control pin assignments and issues no PWM signals. The INA219 is a diagnostic only; its displayed current/power depend on the actual shunt, wiring and sensor configuration and must not be used for flight-critical decisions.

## Tests

```sh
node --test firmware/tests/model.test.cjs  # from repo root
```

CI builds the firmware for the reference target. This verifies compilation, not a physical board, captive-portal behavior on every OS, or electrical safety. 
