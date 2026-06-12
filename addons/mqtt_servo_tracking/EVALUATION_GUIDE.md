# Evaluation Quick Guide

Use this document as the short practical checklist for demonstrating the MQTT servo face tracking project.

## Start Commands

1. Upload/open the ESP8266 sketch:

```text
addons/mqtt_servo_tracking/esp8266/face_tracker_servo/face_tracker_servo.ino
```

Open Serial Monitor at `115200 baud` and confirm Wi-Fi + MQTT are connected.

2. Run the recognizer:

```powershell
cd C:\Users\admin\Documents\code\FaceLocking
python addons/mqtt_servo_tracking/recognize_mqtt.py --speaker Nziza --camera 1
```

Choose `cpu` when prompted.

If the camera does not open:

```powershell
python addons/mqtt_servo_tracking/recognize_mqtt.py --speaker Nziza --camera 0
python addons/mqtt_servo_tracking/recognize_mqtt.py --speaker Nziza --camera 2
```

3. Stop the recognizer:

- Press `q` in the camera window.
- If needed, press `Ctrl + C` in PowerShell.

## Wiring Summary

```text
Servo brown  -> ESP8266 GND
Servo red    -> 5 V / VIN or external regulated 5 V
Servo yellow -> ESP8266 D5 / GPIO14
ESP8266      -> PC using Micro-USB
USB camera   -> PC using USB
```

If using external servo power:

```text
External 5 V + -> Servo red
External 5 V - -> Servo brown and ESP8266 GND
ESP8266 D5     -> Servo yellow
```

## MQTT Settings

```text
Broker: 157.173.101.159
Port: 1883
Movement topic: vision/nziza313/movement
Status topic: vision/nziza313/status
Commands: LEFT, RIGHT, CENTER, SCAN, IDLE
```

## Demo Script

1. Show the wiring and explain: PC does AI, MQTT sends commands, ESP8266 drives servo.
2. Start ESP8266 and show Serial Monitor connected.
3. Start Python recognizer with `--speaker Nziza`.
4. Stand in frame and show the system locks onto Nziza.
5. Move left/right and show servo follows.
6. Add another person/face and show the system ignores them.
7. Hide or leave the frame; show `SCAN` search behavior.
8. Re-enter frame; show reacquisition and tracking resumes.
9. Open the latest log file in `logs/` or `logs/evidence/` as proof.

## Manual MQTT Test

```powershell
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m SCAN
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m CENTER
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m LEFT
mosquitto_pub -h 157.173.101.159 -t vision/nziza313/movement -m RIGHT
```

## What To Say If Asked

- The system does not follow any face. It locks to the enrolled speaker, `Nziza`.
- The PC performs detection, embedding, recognition, tracking, and MQTT publishing.
- MQTT separates the AI computer from the embedded controller.
- The ESP8266 subscribes to motion commands and generates the servo signal.
- Logs provide evidence of identity, confidence/distance, timestamps, lock state, and motor commands.
- `SCAN` is used when the target is temporarily lost, so the camera can reacquire the same speaker.
