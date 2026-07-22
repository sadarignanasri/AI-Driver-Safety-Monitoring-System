"""
===========================================================
AI DRIVER SAFETY MONITORING SYSTEM

main.py

Author : Supritha Reddy

Python Version : 3.11+

===========================================================
"""

# ==========================================================
# IMPORTS
# ==========================================================

import cv2
import time
import random
import mediapipe as mp
import paho.mqtt.client as mqtt

from config import *

from eye_detection import calculate_ear
from mouth_detection import (
    mouth_aspect_ratio,
    get_mouth_status
)

from head_pose import (
    HeadPoseEstimator,
    estimate_head_pose
)

from fatigue_score import FatigueMonitor

# ==========================================================
# MQTT CONFIGURATION
# ==========================================================


mqtt_client = mqtt.Client(
    client_id=MQTT_CLIENT_ID,
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Connected with code:", reason_code)

def on_publish(client, userdata, mid, reason_code=None, properties=None):
    print("Published MID:", mid)

mqtt_client.on_connect = on_connect
mqtt_client.on_publish = on_publish

mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)

mqtt_client.loop_start()

import time

time.sleep(2)

mqtt_client.publish(
    "driver/test",
    "HELLO_NODE_RED",
    qos=0
)

print("HELLO_NODE_RED SENT")

time.sleep(5)
print("Connected?", mqtt_client.is_connected())

result = mqtt_client.publish("driver/test", "HELLO")

print(result.rc)
print("TEST MESSAGE SENT")


topic = f"driver/test/{random.randint(1000,9999)}"

print("Publishing Test Topic:", topic)

mqtt_client.publish(topic, "HELLO")
# ==========================================================
# MQTT VARIABLES
# ==========================================================

last_status = SAFE
last_emergency = ""

temperature = 0.0
humidity = 0.0
gas_value = 0
distance = 0.0

# ==========================================================
# MQTT CALLBACK
# ==========================================================

def on_message(client, userdata, msg):

    global temperature
    global humidity
    global gas_value
    global distance

    try:

        topic = msg.topic
        payload = msg.payload.decode()

        if topic == TOPIC_TEMPERATURE:

            temperature = float(payload)

        elif topic == TOPIC_HUMIDITY:

            humidity = float(payload)

        elif topic == TOPIC_GAS:

            gas_value = int(payload)

        elif topic == TOPIC_DISTANCE:

            distance = float(payload)

    except Exception:

        pass


mqtt_client.on_message = on_message

mqtt_client.subscribe(TOPIC_TEMPERATURE)
mqtt_client.subscribe(TOPIC_HUMIDITY)
mqtt_client.subscribe(TOPIC_GAS)
mqtt_client.subscribe(TOPIC_DISTANCE)

print("Sensor Topics Subscribed")

# ==========================================================
# ESP32 CAM
# ==========================================================

cap = cv2.VideoCapture(STREAM_URL)

if not cap.isOpened():

    print("Unable to connect to ESP32-CAM")
    quit()

print("ESP32-CAM Connected")

# ==========================================================
# MEDIAPIPE FACEMESH
# ==========================================================

mp_face_mesh = mp.solutions.face_mesh

mp_draw = mp.solutions.drawing_utils

mp_styles = mp.solutions.drawing_styles

face_mesh = mp_face_mesh.FaceMesh(

    static_image_mode=False,

    max_num_faces=1,

    refine_landmarks=True,

    min_detection_confidence=0.5,

    min_tracking_confidence=0.5

)

# ==========================================================
# AI ENGINES
# ==========================================================

head_estimator = HeadPoseEstimator()

fatigue_monitor = FatigueMonitor()

# ==========================================================
# DRIVER VARIABLES
# ==========================================================

driver_status = SAFE

status_changed = False

eye_status = "OPEN"

mouth_status = "NORMAL"

pitch = 0.0

yaw = 0.0

EAR = 0.0

MAR = 0.0

fatigue_score = 0

# ==========================================================
# SESSION VARIABLES
# ==========================================================

session_start = time.time()

previous_time = time.time()

fps = 0

# ==========================================================
# AIR QUALITY
# ==========================================================

air_quality = "Normal"

# ==========================================================
# CONSOLE
# ==========================================================

print()

print("===========================================")
print(" AI DRIVER SAFETY MONITORING SYSTEM ")
print("===========================================")
print()

print("System Started Successfully")

print()

# ==========================================================
# MAIN LOOP
# ==========================================================

while True:

    # -----------------------------------
    # TEST MQTT EVERY 5 SECONDS
    # -----------------------------------

    current_time = time.time()

    if int(current_time) % 5 == 0:
        mqtt_client.publish("driver/test", "HELLO FROM PYTHON")
        print("TEST MQTT SENT")

        # Prevent publishing many times in the same second
        time.sleep(1)

    # -----------------------------------

    ret, frame = cap.read()

    if not ret:

        print("Frame Lost")

        continue

    frame = cv2.resize(

        frame,

        (

            FRAME_WIDTH,

            FRAME_HEIGHT

        )

    )

    rgb = cv2.cvtColor(

        frame,

        cv2.COLOR_BGR2RGB

    )

    results = face_mesh.process(rgb)
    # results = face_mesh.process(rgb)
        # ======================================================
    # FACE DETECTION
    # ======================================================

    if results.multi_face_landmarks:

        face_landmarks = results.multi_face_landmarks[0]

        landmarks = face_landmarks.landmark

        # ==================================================
        # DRAW FACEMESH
        # ==================================================

        mp_draw.draw_landmarks(

            image=frame,

            landmark_list=face_landmarks,

            connections=mp_face_mesh.FACEMESH_TESSELATION,

            landmark_drawing_spec=None,

            connection_drawing_spec=
                mp_styles.get_default_face_mesh_tesselation_style()

        )

        # ==================================================
        # EYE ASPECT RATIO (EAR)
        # ==================================================

        leftEAR, rightEAR, EAR = calculate_ear(
            landmarks
        )
        leftEAR, rightEAR, EAR = calculate_ear(
        landmarks
        )

        print(f"EAR = {EAR:.3f}")

        if EAR < EAR_THRESHOLD:

            eye_status = "CLOSED"

        else:

            eye_status = "OPEN"

        # ==================================================
        # MOUTH ASPECT RATIO (MAR)
        # ==================================================

        MAR = mouth_aspect_ratio(
            landmarks
        )

        mouth_status = get_mouth_status(

            MAR,

            MAR_THRESHOLD

        )

        # ==================================================
        # HEAD POSE ESTIMATION
        # ==================================================

        direction, pitch, yaw = estimate_head_pose(

            frame,

            landmarks,

            head_estimator

        )

        # ==================================================
        # FATIGUE ENGINE
        # ==================================================

        state = fatigue_monitor.update(

            EAR,

            MAR,

            direction

        )

        # ==================================================
        # RETRIEVE VALUES
        # ==================================================

        driver_status = state["status"]

        fatigue_score = state["fatigue_score"]

        eye_timer = state["eye_timer"]

        yawn_timer = state["yawn_timer"]

        left_timer = state["left_timer"]

        right_timer = state["right_timer"]

        down_timer = state["down_timer"]

        warning_count = state["warning_count"]

        danger_count = state["danger_count"]

        emergency_count = state["emergency_count"]

        blink_count = state["blink_count"]

        yawn_count = state["yawn_count"]

        max_eye_closure = state["max_eye_closure"]

        average_fatigue = state["average_fatigue"]

        max_fatigue = state["max_fatigue"]

        driving_time = state["driving_time"]

        status_changed = state["status_changed"]

    else:

        driver_status = SAFE

        status_changed = False

        eye_status = "NO FACE"

        mouth_status = "NO FACE"

        direction = "No Face"

        EAR = 0.0

        MAR = 0.0

        pitch = 0.0

        yaw = 0.0

        fatigue_score = 0

        eye_timer = 0.0

        yawn_timer = 0.0

        left_timer = 0.0

        right_timer = 0.0

        down_timer = 0.0

        warning_count = 0

        danger_count = 0

        emergency_count = 0

        blink_count = 0

        yawn_count = 0

        max_eye_closure = 0.0

        average_fatigue = 0.0

        max_fatigue = 0

        driving_time = 0.0
            # ======================================================
    # MQTT STATUS UPDATE
    # Publish only when status changes
    # ======================================================
    if status_changed:
        print("Publishing Driver Status:", driver_status)
        mqtt_client.publish(
            TOPIC_DRIVER_STATUS,
            driver_status,
            qos=1
        )

        mqtt_client.publish(
            TOPIC_DRIVER_EMERGENCY,
            "EMERGENCY" if driver_status == "EMERGENCY" else "CLEAR",
            qos=1
        )
        mqtt_client.loop(0.2)
        time.sleep(0.3)
        print("MQTT Publish Result:", result.rc)
        mqtt_client.publish(
            TOPIC_DRIVER_EMERGENCY,
            "EMERGENCY" if driver_status == "EMERGENCY" else "CLEAR"
        )

        print("MQTT Publish Result:", result.rc)
        print("Emergency Topic Published")

        print("====================================")
        print("Driver Status Changed")
        print("Status :", driver_status)
        print("====================================")
        # -----------------------------------------------
        # Emergency MQTT
        # -----------------------------------------------

        if driver_status == EMERGENCY:

            mqtt_client.publish(

                TOPIC_DRIVER_EMERGENCY,

                "EMERGENCY"

            )

            last_emergency = "EMERGENCY"

        else:

            if last_emergency != "NORMAL":

                mqtt_client.publish(

                    TOPIC_DRIVER_EMERGENCY,

                    "NORMAL"

                )

                last_emergency = "NORMAL"

        last_status = driver_status

    # ======================================================
    # AIR QUALITY
    # ======================================================

    if gas_value < AIR_NORMAL:

        air_quality = "Normal"

    elif gas_value < AIR_POOR:

        air_quality = "Poor Air Quality"

    elif gas_value < AIR_SMOKE:

        air_quality = "Smoke Detected"

    else:

        air_quality = "Gas Leak"

    # ======================================================
    # STATUS COLOR
    # ======================================================

    if driver_status == SAFE:

        status_color = GREEN

    elif driver_status == WARNING:

        status_color = YELLOW

    elif driver_status == DANGER:

        status_color = RED

    else:

        status_color = RED

    # ======================================================
    # FPS
    # ======================================================


    current_time = time.time()

    time_difference = current_time - previous_time

    if time_difference > 0:

        fps = 1.0 / time_difference

    else:

        fps = 0.0

    previous_time = current_time
        # ======================================================
    # DASHBOARD
    # ======================================================

    cv2.putText(
        frame,
        "AI DRIVER SAFETY MONITORING SYSTEM",
        (120,30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        BLUE,
        2
    )

    # ======================================================
    # EAR
    # ======================================================

    cv2.putText(
        frame,
        f"EAR : {EAR:.2f}",
        (20,70),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Eye : {eye_status}",
        (20,100),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Eye Timer : {eye_timer:.1f}s",
        (20,130),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    # ======================================================
    # MAR
    # ======================================================

    cv2.putText(
        frame,
        f"MAR : {MAR:.2f}",
        (20,170),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Mouth : {mouth_status}",
        (20,200),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Yawn Timer : {yawn_timer:.1f}s",
        (20,230),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    # ======================================================
    # HEAD POSE
    # ======================================================

    cv2.putText(
        frame,
        f"Direction : {direction}",
        (20,280),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Pitch : {pitch:.1f}",
        (20,310),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Yaw : {yaw:.1f}",
        (20,340),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    # ======================================================
    # HEAD TIMERS
    # ======================================================

    cv2.putText(
        frame,
        f"Left : {left_timer:.1f}s",
        (20,380),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Right : {right_timer:.1f}s",
        (20,410),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Down : {down_timer:.1f}s",
        (20,440),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    # ======================================================
    # FATIGUE SCORE
    # ======================================================

    cv2.putText(
        frame,
        f"Fatigue Score : {fatigue_score}",
        (20,490),
        cv2.FONT_HERSHEY_SIMPLEX,
        TITLE_SCALE,
        WHITE,
        2
    )

    # ======================================================
    # DRIVER STATUS
    # ======================================================

    cv2.putText(
        frame,
        f"Status : {driver_status}",
        (20,530),
        cv2.FONT_HERSHEY_SIMPLEX,
        STATUS_SCALE,
        status_color,
        3
    )
        # ======================================================
    # ALERT COUNTERS
    # ======================================================

    cv2.putText(
        frame,
        "ALERT COUNTERS",
        (520,70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        BLUE,
        2
    )

    cv2.putText(
        frame,
        f"Warnings : {warning_count}",
        (520,100),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        YELLOW,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Dangers : {danger_count}",
        (520,130),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        RED,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Emergency : {emergency_count}",
        (520,160),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        RED,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Blinks : {blink_count}",
        (520,200),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Yawns : {yawn_count}",
        (520,230),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    # ======================================================
    # AIR QUALITY
    # ======================================================

    cv2.putText(
        frame,
        "AIR QUALITY",
        (520,280),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        BLUE,
        2
    )

    cv2.putText(
        frame,
        f"Temperature : {temperature:.1f} C",
        (520,310),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Humidity : {humidity:.1f} %",
        (520,340),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Gas : {gas_value}",
        (520,370),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Air : {air_quality}",
        (520,400),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        GREEN if air_quality == "Normal" else RED,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Distance : {distance:.1f} cm",
        (520,430),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )
        # ======================================================
    # DRIVER SESSION
    # ======================================================

    cv2.putText(
        frame,
        "DRIVER SESSION",
        (520,480),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        BLUE,
        2
    )

    cv2.putText(
        frame,
        f"Driving Time : {driving_time:.0f} s",
        (520,510),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        WHITE,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Max Eye Closure : {max_eye_closure:.1f} s",
        (520,540),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Avg Fatigue : {average_fatigue:.1f}",
        (520,570),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    cv2.putText(
        frame,
        f"Max Fatigue : {max_fatigue}",
        (520,600),
        cv2.FONT_HERSHEY_SIMPLEX,
        FONT_SCALE,
        CYAN,
        TEXT_THICKNESS
    )

    # ======================================================
    # FPS
    # ======================================================

    cv2.putText(
        frame,
        f"FPS : {fps:.1f}",
        (650,30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        GREEN,
        2
    )

    # ======================================================
    # STATUS BORDER
    # ======================================================

    if driver_status == SAFE:

        border_color = GREEN

    elif driver_status == WARNING:

        border_color = YELLOW

    elif driver_status == DANGER:

        border_color = RED

    else:

        # EMERGENCY
        border_color = RED

    cv2.rectangle(

        frame,

        (5, 5),

        (

            FRAME_WIDTH - 5,

            FRAME_HEIGHT - 5

        ),

        border_color,

        4

    )

    # ======================================================
    # DISPLAY WINDOW
    # ======================================================

    cv2.imshow(

        "AI Driver Safety Monitoring System",

        frame

    )

    # ======================================================
    # EXIT
    # ======================================================

    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):

        print()

        print("Stopping Driver Monitoring...")

        break
    # ==========================================================
# DRIVER REPORT
# ==========================================================

print()
print("==========================================")
print("         DRIVER SESSION REPORT")
print("==========================================")

print(f"Driving Time       : {driving_time:.1f} sec")
print(f"Warnings           : {warning_count}")
print(f"Dangers            : {danger_count}")
print(f"Emergencies        : {emergency_count}")
print(f"Blink Count        : {blink_count}")
print(f"Yawn Count         : {yawn_count}")
print(f"Maximum Eye Close  : {max_eye_closure:.2f} sec")
print(f"Average Fatigue    : {average_fatigue:.2f}")
print(f"Maximum Fatigue    : {max_fatigue}")

print("==========================================")

# ==========================================================
# SAVE DRIVER REPORT
# ==========================================================

report_name = time.strftime(
    "Driver_Report_%Y%m%d_%H%M%S.txt"
)

with open(report_name, "w") as report:

    report.write(
        "=====================================\n"
    )

    report.write(
        "AI DRIVER SAFETY MONITORING REPORT\n"
    )

    report.write(
        "=====================================\n\n"
    )

    report.write(
        f"Driving Time : {driving_time:.1f} sec\n"
    )

    report.write(
        f"Warnings : {warning_count}\n"
    )

    report.write(
        f"Dangers : {danger_count}\n"
    )

    report.write(
        f"Emergencies : {emergency_count}\n"
    )

    report.write(
        f"Blink Count : {blink_count}\n"
    )

    report.write(
        f"Yawn Count : {yawn_count}\n"
    )

    report.write(
        f"Maximum Eye Closure : {max_eye_closure:.2f} sec\n"
    )

    report.write(
        f"Average Fatigue : {average_fatigue:.2f}\n"
    )

    report.write(
        f"Maximum Fatigue : {max_fatigue}\n"
    )

print()
print("Driver Report Saved Successfully")
print(report_name)

# ==========================================================
# MQTT CLEANUP
# ==========================================================

print()
print("Disconnecting MQTT...")

mqtt_client.loop_stop()

mqtt_client.disconnect()

print("MQTT Disconnected")

# ==========================================================
# CAMERA CLEANUP
# ==========================================================

cap.release()

cv2.destroyAllWindows()

print("Camera Released")

print("OpenCV Windows Closed")

# ==========================================================
# PROGRAM CLOSED
# ==========================================================

print()

print("==========================================")
print(" AI DRIVER SAFETY MONITORING STOPPED")
print("==========================================")
