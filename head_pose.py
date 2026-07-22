"""
===========================================================
AI DRIVER SAFETY MONITORING SYSTEM

Head Pose Estimation Module

Features
--------
✓ Stable Head Pose Estimation
✓ Forward
✓ Looking Left
✓ Looking Right
✓ Looking Down
✓ Looking Up
✓ Noise Reduction
✓ Low-pass Filtering
✓ Compatible with fatigue_score.py

Author : AI Driver Safety Project
===========================================================
"""

import cv2
import numpy as np

from config import (
    LEFT_YAW_THRESHOLD,
    RIGHT_YAW_THRESHOLD,
    DOWN_PITCH_THRESHOLD,
    UP_PITCH_THRESHOLD
)

# ==========================================================
# MediaPipe FaceMesh Landmark IDs
# ==========================================================

LANDMARK_IDS = [
    1,      # Nose tip
    199,    # Chin
    33,     # Left eye corner
    263,    # Right eye corner
    61,     # Left mouth corner
    291     # Right mouth corner
]


class HeadPoseEstimator:
    """
    Stable Head Pose Estimator using OpenCV solvePnP().
    """

    def __init__(self):

        # Previous filtered values
        self.pitch = 0.0
        self.yaw = 0.0

        # Smoothing factor
        # Higher = smoother
        self.alpha = 0.80

        # Last valid direction
        self.direction = "Forward"

    # ======================================================
    # Low Pass Filter
    # ======================================================

    def _smooth(self, previous, current):

        return (
            previous * self.alpha +
            current * (1.0 - self.alpha)
        )

    # ======================================================
    # Estimate Pose
    # ======================================================

    def estimate(self, frame, landmarks):

        h, w = frame.shape[:2]

        face2d = []
        face3d = []

        for idx in LANDMARK_IDS:

            lm = landmarks[idx]

            x = lm.x * w
            y = lm.y * h

            face2d.append([x, y])

            face3d.append([
                x,
                y,
                lm.z * 3000
            ])

        face2d = np.array(face2d, dtype=np.float64)
        face3d = np.array(face3d, dtype=np.float64)

        focal = w

        camera_matrix = np.array([
            [focal, 0, w / 2],
            [0, focal, h / 2],
            [0, 0, 1]
        ])

        dist_coeffs = np.zeros((4, 1))

        success, rotation_vec, translation_vec = cv2.solvePnP(
            face3d,
            face2d,
            camera_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE
        )

        if not success:
            return (
                self.direction,
                self.pitch,
                self.yaw
            )

        rotation_matrix, _ = cv2.Rodrigues(rotation_vec)

        angles, _, _, _, _, _ = cv2.RQDecomp3x3(
            rotation_matrix
        )

        pitch = angles[0] * 360
        yaw = angles[1] * 360

        # ---------------------------------------------
        # Smooth values
        # ---------------------------------------------

        self.pitch = self._smooth(
            self.pitch,
            pitch
        )

        self.yaw = self._smooth(
            self.yaw,
            yaw
        )

        # ---------------------------------------------
        # Determine Head Direction
        # ---------------------------------------------

        if self.pitch < DOWN_PITCH_THRESHOLD:

            self.direction = "Looking Down"

        elif self.pitch > UP_PITCH_THRESHOLD:

            self.direction = "Looking Up"

        elif self.yaw < LEFT_YAW_THRESHOLD:

            self.direction = "Looking Left"

        elif self.yaw > RIGHT_YAW_THRESHOLD:

            self.direction = "Looking Right"

        else:

            self.direction = "Forward"

        return (
            self.direction,
            round(self.pitch, 2),
            round(self.yaw, 2)
        )


# ==========================================================
# Wrapper Function
# ==========================================================

def estimate_head_pose(frame, landmarks, estimator):
    """
    Wrapper function used by main.py

    Returns:
        direction
        pitch
        yaw
    """

    return estimator.estimate(
        frame,
        landmarks
    )