# AI-Driver-Safety-Monitoring-System

An AI-powered Driver Safety Monitoring System that combines **Computer Vision** and **IoT** to detect driver fatigue, monitor environmental conditions, and display real-time analytics using **Grafana**.

The system continuously monitors the driver's face using an **ESP32-CAM** while collecting environmental sensor data from an **ESP32**. All data is transmitted through **MQTT**, processed using **Node-RED**, stored in **SQLite**, and visualized through a live **Grafana Dashboard**.

---

# Features

- Eye Closure Detection (EAR)
- Yawn Detection (MAR)
- Head Pose Estimation
- Fatigue Score Calculation
- Driver Status Classification
  - SAFE
  - WARNING
  - DANGER
  - EMERGENCY
- Temperature Monitoring
- Humidity Monitoring
- Gas Leakage Detection
- Obstacle Distance Detection
- Real-Time MQTT Communication
- Node-RED Data Processing
- SQLite Database Logging
- Grafana Dashboard Visualization
- Emergency Alert Generation
- Driver Session Statistics

---

# System Architecture

```
                ESP32 Sensors
      (DHT11, MQ2, Ultrasonic)
                    │
                    ▼
             MQTT Broker (EMQX)
                    │
                    ▼
                Node-RED
                    │
                    ▼
             SQLite Database
                    │
                    ▼
            Grafana Dashboard

                    ▲
                    │
            Driver Status (MQTT)
                    ▲
                    │
        Python AI Detection System
                    ▲
                    │
             ESP32-CAM Stream
```

---

# Hardware Components

- ESP32
- ESP32-CAM
- DHT11 Temperature & Humidity Sensor
- MQ2 Gas Sensor
- HC-SR04 Ultrasonic Sensor
- Buzzer
- LEDs
- Laptop/PC

---

# Software and Technologies

- Python
- OpenCV
- MediaPipe Face Mesh
- MQTT (EMQX Broker)
- Node-RED
- SQLite
- Grafana
- Arduino IDE

---

# AI Modules

- Eye Aspect Ratio (EAR)
- Mouth Aspect Ratio (MAR)
- Head Pose Estimation
- Blink Detection
- Yawn Detection
- Fatigue Score Calculation
- Driver Status Classification

---

# Dashboard Features

The Grafana Dashboard displays:

- Temperature
- Humidity
- Gas Level
- Distance
- Driver Status
- Emergency Status
- Live Sensor Graphs
- Latest Sensor Readings

---

# Project Structure

```
AI-Driver-Safety-Monitoring-System
│
├── CameraWebServer.ino
├── my_new_DriverSafetyESP32.ino
│
├── main.py
├── config.py
├── face_mesh.py
├── eye_detection.py
├── mouth_detection.py
├── head_pose.py
├── fatigue_score.py
│
└── README.md
```

---

# Workflow

1. ESP32 collects temperature, humidity, gas, and distance sensor data.
2. ESP32-CAM streams live video to the Python application.
3. Python performs AI-based driver fatigue detection.
4. Driver status and sensor data are published through MQTT.
5. Node-RED subscribes to MQTT topics and processes the incoming data.
6. Sensor readings are stored in a SQLite database.
7. Grafana visualizes the live sensor data and driver status.
8. Alerts are generated when unsafe driving conditions are detected.

---

# Results

- Real-time Driver Monitoring
- AI-based Fatigue Detection
- Approximately 20 FPS Processing
- Live MQTT Communication
- Continuous SQLite Data Logging
- Real-Time Grafana Dashboard
- Driver Status Classification
- Emergency Alert Generation

---

# Future Enhancements

- GPS Tracking
- Cloud Database Integration
- Mobile Application
- SMS/Email Notifications
- Voice Alert System
- Driver Face Recognition
- Accident Detection
- Historical Analytics
- Remote Monitoring
- User Authentication

---

# Project Screenshots

## AI Detection Window

<img width="799" height="631" alt="Screenshot 2026-07-22 151414" src="https://github.com/user-attachments/assets/782ccb72-86ec-43c6-9ab0-292ef57634eb" />
<img width="805" height="637" alt="Screenshot 2026-07-22 151359" src="https://github.com/user-attachments/assets/07cae0db-7bea-4bc1-83d6-cec503cf3f72" />

## Grafana Dashboard

http://localhost:3000/d/adlh555/driver-safety-dashboard?orgId=1&from=now-30m&to=now&timezone=browser&refresh=5s
<img width="1534" height="806" alt="Screenshot 2026-07-22 151208" src="https://github.com/user-attachments/assets/fcc872fd-a568-4295-8258-c40b6f6bcae7" />
<img width="1541" height="724" alt="Screenshot 2026-07-22 151229" src="https://github.com/user-attachments/assets/59728ae3-4947-4eca-a806-a215b8ba4ea2" />

## Node-RED Flow
http://127.0.0.1:1880/#flow/e9fe565a936363f6
<img width="1711" height="852" alt="image" src="https://github.com/user-attachments/assets/42a2e149-f627-4965-af44-2cf04c45d59e" />

---

# Tech Stack

- Python
- OpenCV
- MediaPipe
- ESP32
- ESP32-CAM
- MQTT
- Node-RED
- SQLite
- Grafana
- Arduino IDE
