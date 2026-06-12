# MQTT Servo Face Tracking Add-on

This add-on demonstrates an AI-powered single-speaker camera tracking system. A PC runs face detection, face recognition, speaker lock, tracking, and MQTT command publishing. An ESP8266 receives the MQTT movement commands over Wi-Fi and drives a servo motor so the mounted camera can rotate horizontally toward the enrolled speaker.

The system is designed for one authorized speaker. In the current evaluation setup, the enrolled speaker is `Nziza`.

## Current Evaluation Configuration

| Item | Value |
| --- | --- |
| Target speaker | `Nziza` |
| ESP8266 Wi-Fi SSID | `EdNet` |
| MQTT broker | `157.173.101.159` |
| MQTT port | `1883` |
| Movement topic | `vision/nziza313/movement` |
| Status topic | `vision/nziza313/status` |
| Servo signal pin | ESP8266 `D5` / GPIO14 |
| Camera | USB camera connected to the PC |

Keep the PC, ESP8266, and broker reachable on the network used during the demo.

## Files

- `recognize_mqtt.py` - face recognition, single-speaker lock, tracking, evidence logging, and MQTT command publishing.
- `esp8266/face_tracker_servo/face_tracker_servo.ino` - ESP8266 firmware that subscribes to movement commands and controls the servo.
- `esp8266/upload.ps1` - optional helper script for compiling/uploading with `arduino-cli`.
- `../../dashboard/index.html` - optional browser dashboard for viewing MQTT status messages.
- `../../data/enroll/Nziza/` - enrolled face samples for the target speaker.
- `../../data/db/face_db.json` and `../../data/db/face_db.npz` - stored speaker face profile/template.
- `../../logs/` and `../../logs/evidence/` - action history and structured evidence logs.

## System Flow

```mermaid
flowchart LR
    A[USB camera frame] --> B[Detect faces]
    B --> C[Compute face embeddings]
    C --> D[Compare with Nziza profile]
    D --> E{Nziza found?}
    E -- yes --> F[Compute face center error]
    F --> G[Smooth error and apply deadzone]
    G --> H[LEFT / RIGHT / CENTER]
    E -- no --> I{Missing longer than scan delay?}
    I -- yes --> J[SCAN]
    I -- no --> K[IDLE]
    H --> L[Publish MQTT command]
    J --> L
    K --> L
    L --> M[ESP8266 subscriber]
    M --> N[Servo on D5 rotates camera]
```

## MQTT Commands

The Python program publishes simple movement payloads:

| Command | Meaning |
| --- | --- |
| `LEFT` | The locked speaker is left of the frame center, so the camera should rotate left. |
| `RIGHT` | The locked speaker is right of the frame center, so the camera should rotate right. |
| `CENTER` | The speaker is centered; hold the current servo position. |
| `SCAN` | The locked speaker is missing; sweep left/right to reacquire the same speaker. |
| `IDLE` | No active movement request. |

The ESP8266 firmware accepts both `SCAN` and `SEARCH` for search mode, so manual testing can use either word.

## Wiring

Servo wire colors in this setup:

| Servo wire | Meaning | Connect to |
| --- | --- | --- |
| Brown | Ground | ESP8266 `GND` and external supply ground if used |
| Red | Power | Stable 5 V supply or ESP8266 `VIN` if the servo load is light |
| Yellow | Signal | ESP8266 `D5` / GPIO14 |

Basic wiring diagram:

```text
                 USB cable
PC/laptop  ------------------>  ESP8266 / NodeMCU
                                  |
                                  | D5 / GPIO14  ---- yellow servo signal
                                  | VIN / 5V     ---- red servo power
                                  | GND          ---- brown servo ground
                                  |
                               Servo motor
                                  |
                              Camera mount

USB camera ------------------>  PC/laptop
```

Recommended stable-power wiring:

```text
ESP8266 D5 / GPIO14  ---------- yellow servo signal
ESP8266 GND          ---------- brown servo ground
External 5V +        ---------- red servo power
External 5V -        ---------- ESP8266 GND and brown servo ground
```

Important: the ESP8266 and servo power supply must share ground. If the servo jitters, shakes, resets the board, or carries the camera weight, use a separate regulated 5 V supply instead of powering the servo only from USB/VIN.

## ESP8266 Setup

1. Open this sketch in Arduino IDE:

   ```text
   addons/mqtt_servo_tracking/esp8266/face_tracker_servo/face_tracker_servo.ino
   ```

2. Confirm the Wi-Fi and MQTT settings:

   ```cpp
   const char* WIFI_SSID = "EdNet";
   const char* WIFI_PASSWORD = "Huawei@123";
   const char* MQTT_SERVER = "157.173.101.159";
   const uint16_t MQTT_PORT = 1883;
   const char* MQTT_TOPIC = "vision/nziza313/movement";
   ```

3. Select the ESP8266 board, usually `NodeMCU 1.0 (ESP-12E Module)`.

4. Select the correct COM port.

5. Upload the sketch.

6. Open Serial Monitor at `115200 baud`.

Expected successful messages:

```text
[WiFi] Connected
[MQTT] Connecting... Connected
[MQTT] Subscribed: vision/nziza313/movement
```

## Python Setup

From the repo root:

```powershell
cd C:\Users\admin\Documents\code\FaceLocking
pip install -r requirements.txt
```

Run the recognizer for the evaluation speaker:

```powershell
python addons/mqtt_servo_tracking/recognize_mqtt.py --speaker Nziza --camera 1
```

When asked for the ONNX Runtime provider, choose:

```text
cpu
```

If camera `1` does not open, try:

```powershell
python addons/mqtt_servo_tracking/recognize_mqtt.py --speaker Nziza --camera 0
python addons/mqtt_servo_tracking/recognize_mqtt.py --speaker Nziza --camera 2
```

To stop the camera window, click the window and press `q`. If it does not close, press `Ctrl + C` in PowerShell.

## Manual Servo/MQTT Test

Use these commands to prove the broker, topic, ESP8266 subscription, and servo are working:

```powershell
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m SCAN
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m CENTER
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m LEFT
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m RIGHT
```

If `mosquitto_pub` is not installed or not on PATH, use the Python recognizer and ESP Serial Monitor instead.

## Evidence Logs

The system records evidence for assessment:

- `logs/Nziza_history_*.txt` - action history from recognition/locking runs.
- `logs/evidence/face_tracking_evidence_*.jsonl` - structured records with timestamps, target identity, confidence/distance, lock state, motor command, tracking error, and MQTT publish result.

Keep the latest successful run log for evaluation. It proves that the system recognized `Nziza`, generated movement commands, and published them through MQTT.

## Evaluation Demo Checklist

Before the assessor watches:

1. ESP8266 is uploaded and Serial Monitor shows Wi-Fi + MQTT connected.
2. Servo signal is on `D5` / GPIO14.
3. Servo brown wire is on `GND`, red wire is on 5 V/VIN, yellow wire is on `D5`.
4. Camera is connected to the PC and opens with the selected camera index.
5. Python runs with `--speaker Nziza`.
6. Logs are being created in `logs/` or `logs/evidence/`.

Demo sequence:

1. Show `Nziza` is recognized and locked.
2. Move `Nziza` left and right; servo follows.
3. Bring another face into frame; system ignores the non-target face.
4. Temporarily hide or move `Nziza` out of frame; system publishes `SCAN` and searches.
5. Bring `Nziza` back; system reacquires the same speaker and resumes tracking.
6. Show the latest log file as evidence.

## Tuning Notes

If the servo shakes while tracking:

- Increase `--center-zone-ratio` or `--deadzone-px` in the Python command.
- Increase `--command-confirm-frames`.
- Increase `--command-hold-sec`.
- Reduce `TRACK_STEP` in the ESP sketch.
- Use a stronger regulated 5 V servo power supply.

If the servo shakes during scan:

- Keep `SEARCH_STEP` small.
- Increase `SEARCH_INTERVAL_MS`.
- Check that the camera mount is not loose.
- Use external 5 V servo power with common ground.

If the camera moves away from the speaker instead of toward them, flip this value in the ESP sketch:

```cpp
const bool REVERSE_SERVO = true;
```

to:

```cpp
const bool REVERSE_SERVO = false;
```

## Troubleshooting

| Problem | Likely cause | Fix |
| --- | --- | --- |
| ESP shows `[WiFi] Failed` | Wrong SSID/password or ESP cannot use that network | Confirm Wi-Fi is 2.4 GHz compatible and credentials match. |
| ESP shows MQTT `rc=-2` | Broker unreachable from ESP | Check Wi-Fi internet, broker IP, and port `1883`. |
| Python says camera not opened | Wrong camera index | Try `--camera 0`, `--camera 1`, or `--camera 2`. |
| Servo does not move but MQTT connects | Wiring or power issue | Check D5/yellow, GND/brown, 5 V/red, and common ground. |
| Servo moves randomly | Public topic collision or weak power | Use private topic `vision/nziza313/movement` and stable 5 V power. |
| Servo jitters near center | Commands are switching too often | Increase deadzone/center-zone and reduce servo step speed. |
| Recognizer says model missing | Missing model file | Confirm `models/face_landmarker.task` and `models/embedder_arcface.onnx` exist. |

## Assessment Requirement Mapping

| Requirement | Project evidence |
| --- | --- |
| Enroll 10-30 speaker images | `data/enroll/Nziza/` contains enrolled images. |
| Store reusable face profile | `data/db/face_db.json` and `data/db/face_db.npz`. |
| Recognize only enrolled speaker | Run with `--speaker Nziza`; non-target faces are ignored. |
| Track speaker and generate commands | `recognize_mqtt.py` computes horizontal error and publishes `LEFT`, `RIGHT`, `CENTER`, `SCAN`, `IDLE`. |
| MQTT publish/subscribe | Python publishes to `vision/nziza313/movement`; ESP8266 subscribes. |
| Drive servo using ESP8266 | ESP8266 outputs servo control on `D5` / GPIO14. |
| Search and reacquire after occlusion | Missing speaker triggers `SCAN`; reacquisition resumes tracking. |
| Logging and evidence | `logs/` and `logs/evidence/` contain action/evidence records. |
| Wiring and stable motion | Wiring table, common-ground rule, and power notes documented above. |
