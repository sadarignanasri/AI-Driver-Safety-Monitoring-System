"""
===========================================================
AI DRIVER SAFETY MONITORING SYSTEM
Configuration File

All project constants are stored here.

Changing any threshold here automatically updates
the entire project.
===========================================================
"""

# ==========================================================
# ESP32-CAM
# ==========================================================

STREAM_URL = "http://192.168.137.51:81/stream"

FRAME_WIDTH = 800
FRAME_HEIGHT = 600

# ==========================================================
# MQTT CONFIGURATION
# ==========================================================

MQTT_BROKER = "broker.emqx.io"
MQTT_PORT = 1883

MQTT_CLIENT_ID = "DriverSafetyPython"

TOPIC_DRIVER_STATUS = "driver/status"
TOPIC_DRIVER_EMERGENCY = "driver/emergency"

TOPIC_TEMPERATURE = "driver/temperature"
TOPIC_HUMIDITY = "driver/humidity"
TOPIC_GAS = "driver/gas"
TOPIC_DISTANCE = "driver/distance"

# ==========================================================
# EAR / MAR THRESHOLDS
# ==========================================================

EAR_THRESHOLD = 0.22
MAR_THRESHOLD = 0.65

# ==========================================================
# HEAD POSE THRESHOLDS (degrees)
# ==========================================================

LEFT_YAW_THRESHOLD = -18
RIGHT_YAW_THRESHOLD = 18

DOWN_PITCH_THRESHOLD = -18
UP_PITCH_THRESHOLD = 18


# ======================================================
# DRIVER STATUS TIMINGS
# ======================================================

WARNING_YAWN_TIME = 2.0

WARNING_LEFT_TIME = 2.0
WARNING_RIGHT_TIME = 2.0

DANGER_EYE_TIME = 1.0
EMERGENCY_EYE_TIME = 3.0

DANGER_HEAD_DOWN_TIME = 1.0
EMERGENCY_HEAD_DOWN_TIME = 3.0

# ==========================================================
# FATIGUE SCORE WEIGHTS
# ==========================================================

FATIGUE_EYE_WEIGHT = 45
FATIGUE_YAWN_WEIGHT = 20
FATIGUE_HEAD_WEIGHT = 35

MAX_FATIGUE_SCORE = 100

# ==========================================================
# DRIVER STATES
# ==========================================================

SAFE = "SAFE"

WARNING = "WARNING"

DANGER = "DANGER"

EMERGENCY = "EMERGENCY"

# ==========================================================
# AIR QUALITY CLASSIFICATION
# MQ Sensor (ADC)
# ==========================================================

AIR_NORMAL = 600
AIR_POOR = 1200
AIR_SMOKE = 2200
AIR_GAS_LEAK = 3200

# ==========================================================
# GUI SETTINGS
# ==========================================================

FONT_SCALE = 0.65
TITLE_SCALE = 0.85
STATUS_SCALE = 0.9

TEXT_THICKNESS = 2

# ==========================================================
# COLORS (BGR)
# ==========================================================

GREEN = (0, 255, 0)

YELLOW = (0, 255, 255)

RED = (0, 0, 255)

WHITE = (255, 255, 255)

BLUE = (255, 0, 0)

CYAN = (255, 255, 0)

MAGENTA = (255, 0, 255)

# ==========================================================
# REPORT SETTINGS
# ==========================================================

REPORT_FOLDER = "reports"

REPORT_TIME_FORMAT = "%d-%m-%Y %H:%M:%S"

# ==========================================================
# FPS
# ==========================================================

FPS_SMOOTHING = 10