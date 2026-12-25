# Kestrel Ground Station // R04

A dedicated, local-first ESP32 ground computer separated from the aircraft CAD project. It hosts a responsive diagnostic dashboard, keeps a device archive, and presents editable hardware profiles plus offline waypoint drafts. It is not a flight controller and must not be used to command a flying aircraft.

## What is actually implemented

| Capability | R04 status |
|---|---|
| WPA2 Wi-Fi hotspot and captive portal | ESP-IDF AP, captive DNS and HTTP redirect. The device prints the SSID and generated per-device password to its USB serial console. |
| Configuration | Save a hardware profile locally and in NVS on the device; configure pins, bus addresses, GPS baud and calibration metadata. Duplicate and invalid GPIOs rejected. Restart to apply diagnostic bus settings. |
| Ground diagnostics | Read-only I²C discovery, INA219 bus/shunt register monitoring with a configured physical shunt value. The actual board and sensor are not yet tested. |
| Servo/ESC/GPS | Profile entries only. No actuation, active calibration or automatic output tests. |
| GY-9250 / FlySky | Read-only MPU-9250 identity and iBUS framing diagnostics. Neither proves a healthy IMU or independent pilot override. |
| Route | Local waypoint drafts; import JSON, CSV, GPX or KML, edit coordinates, export JSON, view a schematic. Not an airspace map. No mission transfer or execution. |
| Monitor | Live uptime, free heap and read-only INA219 data; device JSONL archive (15 s interval, bounded rotation); versioned import/export and session-separated browser archive. Missing sensors are shown as missing, not simulated. |
| Offline app | HTTPS PWA with cached assets, local data and an explicit disconnected state. |

## Build on Mac or Linux

Install the [ESP-IDF](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/get-started/linux-macos-setup.html) command-line tools first. The reference target is the original ESP32 with at least 4 MB flash. Other ESP32 variants and board-specific pin availability are not verified. Do not attach any propulsion or control hardware to this ground-only image.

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
- **Controller-supervision foundation:** `main/core/supervisor.*` is a hardware-independent status module; it explicitly distinguishes valid serial frames, stale data, and an actual verified independent pilot override. The latter is not established by this release. `main/core/receiver_diag.*` observes iBUS frame integrity without extracting pilot commands. No output driver or arming path exists.
- **Flight-computer foundation:** `main/core/flight_computer.*` constructs immutable diagnostic snapshots consumed by the device web interface and archive. HTTP never writes into controller state.
- **Physical flight controller:** not implemented. No actuation, automated takeoff, autonomous guidance, or real-flight learning. This ground firmware must not be used to command an aircraft. The exact receiver model/protocol, actuator hardware, independent manual override, and aircraft validation are still unresolved.

The project has no default control pin assignments and issues no PWM signals. The INA219 is a diagnostic only; its displayed current/power depend on the actual shunt, wiring and sensor configuration and must not be used for flight-critical decisions.

## Tests

```sh
node --test firmware/tests/model.test.cjs  # from repo root
sh firmware/tests/test_core.sh
```

CI builds the firmware for the reference target. This verifies compilation, not a physical board, captive-portal behavior on every OS, or electrical safety.

## R02 diagnostics

The declared board is a classic ESP32 NodeMCU and the sensor is sold as GY-9250. Board pin availability and the actual sensor chip must still be verified. The identity probe reads the MPU-9250 WHO_AM_I register (see the [manufacturer register map](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-9250-Register-Map.pdf)); an identity response is not a calibration, sensor-fusion result, or flight-health determination. FlySky receivers come in multiple output variants. The optional RX diagnostic profile accepts iBUS frame observations only, never commands; the specific receiver model is not yet confirmed. A receiver must not be considered an independent override solely on the basis of data appearing on UART.

The browser provides live controller-supervision diagnostics, and records the statuses with power/uptime samples. Old profile and archive files remain compatible. Offline displays never invent data or indicate pilot authority.

## R03 portable archives

The monitor is not tied to Kestrel geometry. Compatible diagnostic recorders can export an object with `schema: 1` and a `samples` array. Each sample has an opaque, nonempty recording-session identifier (at most 64 characters) and a nonnegative finite elapsed time `t` in seconds. Voltage, current, power, heap and diagnostic fields are optional; unknown measurements remain null. The previous unversioned JSON format and raw sample arrays remain importable.

Records are merged by session and elapsed time, not by uptime alone. Select a recording session to inspect its data chronologically; the chart does not connect distinct sessions or interpolate missing readings. Archive capacity remains 20,000 browser samples. This is diagnostic data portability only: no controller, actuator output, navigation or command interface has been added.


## R04 offline app shell

The HTTPS service worker installs a complete versioned snapshot of the six application assets. It serves only those assets from its own cache, never device API responses or unrelated websites. A replacement worker waits for older tabs to close before switching the cached release. If a replacement cannot download every asset, the previous release remains installed. Close all open ground-station tabs (including the installed app) and reopen after an online update to activate the new release. Local archive and profile storage is independent of the app shell cache.

This is a ground-station reliability change, not a flight-control change.
