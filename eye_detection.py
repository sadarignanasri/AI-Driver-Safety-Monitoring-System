"""
===========================================================
AI DRIVER SAFETY MONITORING SYSTEM
Eye Detection Module

Functions:
    • Calculate Eye Aspect Ratio (EAR)
    • Detect eye closure
    • Return average EAR

Author : AI Driver Safety Project
===========================================================
"""

import math

# ==========================================================
# MediaPipe FaceMesh Landmark IDs
# ==========================================================

# Left Eye
LEFT_EYE = [33, 160, 158, 133, 153, 144]

# Right Eye
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

# ==========================================================
# Distance Between Two Landmarks
# ==========================================================

def distance(p1, p2):
    """
    Euclidean distance between two MediaPipe landmarks.
    """
    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )

# ==========================================================
# Calculate EAR for One Eye
# ==========================================================

def eye_aspect_ratio(landmarks, eye_points):
    """
    Calculate Eye Aspect Ratio (EAR).

    Formula:
        EAR = (A + B) / (2 * C)

    where
        A = vertical distance 1
        B = vertical distance 2
        C = horizontal distance
    """

    p1 = landmarks[eye_points[0]]
    p2 = landmarks[eye_points[1]]
    p3 = landmarks[eye_points[2]]
    p4 = landmarks[eye_points[3]]
    p5 = landmarks[eye_points[4]]
    p6 = landmarks[eye_points[5]]

    vertical1 = distance(p2, p6)
    vertical2 = distance(p3, p5)

    horizontal = distance(p1, p4)

# Prevent division by zero
    if horizontal == 0:
        return 0.0

    ear = (vertical1 + vertical2) / (2.0 * horizontal)

    return ear

# ==========================================================
# Average EAR
# ==========================================================

def calculate_ear(landmarks):
    """
    Returns:
        leftEAR
        rightEAR
        averageEAR
    """

    leftEAR = eye_aspect_ratio(
        landmarks,
        LEFT_EYE
    )

    rightEAR = eye_aspect_ratio(
        landmarks,
        RIGHT_EYE
    )

    averageEAR = (leftEAR + rightEAR) / 2.0

    return leftEAR, rightEAR, averageEAR

# ==========================================================
# Eye Status
# ==========================================================

def get_eye_status(ear, threshold):
    """
    Determine whether the eyes are open or closed.

    Returns:
        "OPEN"
        "CLOSED"
    """

    if ear < threshold:
        return "CLOSED"

    return "OPEN"