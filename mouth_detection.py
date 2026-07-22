"""
===========================================================
AI DRIVER SAFETY MONITORING SYSTEM

Mouth Detection Module

Functions
---------
• Calculate Mouth Aspect Ratio (MAR)
• Detect Yawning

===========================================================
"""

import math

# ==========================================================
# MediaPipe FaceMesh Mouth Landmarks
# ==========================================================

UPPER_LIP = 13
LOWER_LIP = 14

LEFT_MOUTH = 78
RIGHT_MOUTH = 308


# ==========================================================
# Distance Between Two Landmarks
# ==========================================================

def distance(p1, p2):
    """
    Calculate Euclidean distance between two landmarks.
    """

    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


# ==========================================================
# Mouth Aspect Ratio (MAR)
# ==========================================================

def mouth_aspect_ratio(landmarks):
    """
    Calculate Mouth Aspect Ratio (MAR)

    MAR = Vertical Mouth Distance /
          Horizontal Mouth Distance
    """

    top = landmarks[UPPER_LIP]
    bottom = landmarks[LOWER_LIP]

    left = landmarks[LEFT_MOUTH]
    right = landmarks[RIGHT_MOUTH]

    vertical = distance(top, bottom)
    horizontal = distance(left, right)

    # Prevent division by zero
    if horizontal == 0:
        return 0.0

    mar = vertical / horizontal

    return mar


# ==========================================================
# Mouth Status
# ==========================================================

def get_mouth_status(mar, threshold):
    """
    Returns:
        NORMAL
        YAWNING
    """

    if mar >= threshold:
        return "YAWNING"

    return "NORMAL"