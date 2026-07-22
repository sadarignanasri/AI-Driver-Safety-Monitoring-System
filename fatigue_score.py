"""
===========================================================
AI DRIVER SAFETY MONITORING SYSTEM

Fatigue Engine

This module is the ONLY place that decides
the driver status.

Priority

EMERGENCY
    ↓
DANGER
    ↓
WARNING
    ↓
SAFE

===========================================================
"""

import time

from config import *


class FatigueMonitor:

    def __init__(self):

        # ==================================================
        # SESSION
        # ==================================================

        self.session_start = time.time()

        self.frame_count = 0

        # ==================================================
        # DRIVER STATUS
        # ==================================================

        self.driver_status = SAFE
        self.previous_status = SAFE

        # ==================================================
        # FATIGUE SCORE
        # ==================================================

        self.fatigue_score = 0

        self.max_fatigue = 0

        self.total_fatigue = 0

        self.average_fatigue = 0

        # ==================================================
        # EYE TIMER
        # ==================================================

        self.eye_start = None

        self.eye_timer = 0.0

        self.max_eye_closure = 0.0

        # ==================================================
        # YAWN TIMER
        # ==================================================

        self.yawn_start = None

        self.yawn_timer = 0.0

        # ==================================================
        # HEAD TIMERS
        # ==================================================

        self.left_start = None
        self.right_start = None
        self.down_start = None

        self.left_timer = 0.0
        self.right_timer = 0.0
        self.down_timer = 0.0

        # ==================================================
        # EVENT FLAGS
        # Prevent duplicate counting
        # ==================================================

        self.eye_event = False
        self.yawn_event = False

        self.left_event = False
        self.right_event = False
        self.down_event = False

        # ==================================================
        # ALERT COUNTERS
        # ==================================================

        self.warning_count = 0

        self.danger_count = 0

        self.emergency_count = 0

        self.blink_count = 0

        self.yawn_count = 0

        # ==================================================
        # BLINK DETECTION
        # ==================================================

        self.eye_closed_last_frame = False

        # ==================================================
        # STATUS CHANGE FLAG
        # Used for MQTT
        # ==================================================

        self.status_changed = False

        # ==================================================
        # LAST UPDATE
        # ==================================================

        self.current_time = time.time()

    # ======================================================
    # Update Clock
    # ======================================================

    def update_clock(self):

        self.current_time = time.time()

        self.frame_count += 1

    # ======================================================
    # Driving Time
    # ======================================================

    def get_driving_time(self):

        return self.current_time - self.session_start

    # ======================================================
    # Reset One Timer
    # ======================================================

    def reset_timer(self, timer_name):

        if timer_name == "eye":

            self.eye_start = None
            self.eye_timer = 0

        elif timer_name == "yawn":

            self.yawn_start = None
            self.yawn_timer = 0

        elif timer_name == "left":

            self.left_start = None
            self.left_timer = 0

        elif timer_name == "right":

            self.right_start = None
            self.right_timer = 0

        elif timer_name == "down":

            self.down_start = None
            self.down_timer = 0

    # ======================================================
    # Reset Status Change
    # ======================================================

    def clear_status_flag(self):

        self.status_changed = False
            # ======================================================
    # Eye Detection & Blink Detection
    # ======================================================

    # ======================================================
# Eye Detection & Blink Detection
# ======================================================

    def update_eye(self, ear):

        if ear < EAR_THRESHOLD:

            # Eyes just became closed
            if self.eye_start is None:

                self.eye_start = self.current_time

            # Calculate eye closure duration
            self.eye_timer = self.current_time - self.eye_start

            # Debug (Remove later if desired)
            print(
                f"EAR: {ear:.3f} | "
                f"Eye Timer: {self.eye_timer:.2f}s"
            )

            # Update maximum eye closure time
            if self.eye_timer > self.max_eye_closure:

                self.max_eye_closure = self.eye_timer

            self.eye_closed_last_frame = True

        else:

            # Count one blink when eyes reopen
            if self.eye_closed_last_frame:

                self.blink_count += 1

            self.eye_closed_last_frame = False

            self.eye_start = None

            self.eye_timer = 0.0

    # ======================================================
    # Yawn Detection
    # ======================================================

    def update_yawn(self, mar):

        if mar > MAR_THRESHOLD:

            if self.yawn_start is None:

                self.yawn_start = self.current_time

            self.yawn_timer = (
                self.current_time -
                self.yawn_start
            )

            # Count only one yawn
            if (
                self.yawn_timer >= WARNING_YAWN_TIME
                and
                not self.yawn_event
            ):

                self.yawn_count += 1

                self.yawn_event = True

        else:

            self.yawn_start = None

            self.yawn_timer = 0.0

            self.yawn_event = False

    # ======================================================
    # Head Left Timer
    # ======================================================

    def update_left(self, direction):

        if direction == "Looking Left":

            if self.left_start is None:

                self.left_start = self.current_time

            self.left_timer = (
                self.current_time -
                self.left_start
            )

        else:

            self.left_start = None

            self.left_timer = 0.0

    # ======================================================
    # Head Right Timer
    # ======================================================

    def update_right(self, direction):

        if direction == "Looking Right":

            if self.right_start is None:

                self.right_start = self.current_time

            self.right_timer = (
                self.current_time -
                self.right_start
            )

        else:

            self.right_start = None

            self.right_timer = 0.0

    # ======================================================
    # Head Down Timer
    # ======================================================

    def update_down(self, direction):

        if direction == "Looking Down":

            if self.down_start is None:

                self.down_start = self.current_time

            self.down_timer = (
                self.current_time -
                self.down_start
            )

        else:

            self.down_start = None

            self.down_timer = 0.0

    # ======================================================
    # Update All Timers
    # ======================================================

    def update_timers(
        self,
        ear,
        mar,
        direction
    ):

        self.update_clock()

        self.update_eye(ear)

        self.update_yawn(mar)

        self.update_left(direction)

        self.update_right(direction)

        self.update_down(direction)
            # ======================================================
    # Calculate Fatigue Score
    # ======================================================

    def calculate_fatigue_score(self):

        score = 0

        # Eyes
        if self.eye_timer >= 1:
            score += 15

        if self.eye_timer >= 2:
            score += 15

        if self.eye_timer >= DANGER_EYE_TIME:
            score += 20

        if self.eye_timer >= EMERGENCY_EYE_TIME:
            score += 30

        # Yawning
        if self.yawn_timer >= WARNING_YAWN_TIME:
            score += 15

        # Looking Left
        if self.left_timer >= WARNING_LEFT_TIME:
            score += 10

        # Looking Right
        if self.right_timer >= WARNING_RIGHT_TIME:
            score += 10

        # Head Down
        if self.down_timer >= DANGER_HEAD_DOWN_TIME:
            score += 20

        if self.down_timer >= EMERGENCY_HEAD_DOWN_TIME:
            score += 20

        self.fatigue_score = min(score, MAX_FATIGUE_SCORE)

        # Statistics
        if self.fatigue_score > self.max_fatigue:
            self.max_fatigue = self.fatigue_score

        self.total_fatigue += self.fatigue_score

        if self.frame_count > 0:
            self.average_fatigue = (
                self.total_fatigue /
                self.frame_count
            )

    # ======================================================
    # Driver Status Engine
    # ======================================================

    # ======================================================
# Driver Status Engine
# ======================================================

    def update_driver_status(self):

        self.previous_status = self.driver_status

        # -----------------------------
        # EMERGENCY
        # -----------------------------

        if self.eye_timer >= 3.0:

            self.driver_status = EMERGENCY

        elif self.down_timer >= 3.0:

            self.driver_status = EMERGENCY

        # -----------------------------
        # DANGER
        # -----------------------------

        elif self.eye_timer >= 1.0:

            self.driver_status = DANGER

        elif self.down_timer >= 1.0:

            self.driver_status = DANGER

        # -----------------------------
        # WARNING
        # -----------------------------

        elif (
            self.yawn_timer >= 2.0
            or self.left_timer >= 2.0
            or self.right_timer >= 2.0
        ):

            self.driver_status = WARNING

        # -----------------------------
        # SAFE
        # -----------------------------

        else:

            self.driver_status = SAFE

        self.status_changed = (
            self.driver_status != self.previous_status
        )

        if self.status_changed:

            print()

            print("==============================")
            print("STATUS CHANGED")
            print(self.previous_status, "->", self.driver_status)
            print("==============================")

            if self.driver_status == WARNING:

                self.warning_count += 1

            elif self.driver_status == DANGER:

                self.danger_count += 1

            elif self.driver_status == EMERGENCY:

                self.emergency_count += 1

    # ======================================================
    # Main Update Function
    # ======================================================

    def update(
        self,
        ear,
        mar,
        direction
    ):

        self.update_timers(
            ear,
            mar,
            direction
        )

        self.calculate_fatigue_score()

        self.update_driver_status()

        return {

            "status":
                self.driver_status,

            "status_changed":
                self.status_changed,

            "fatigue_score":
                int(self.fatigue_score),

            "eye_timer":
                round(self.eye_timer, 2),

            "yawn_timer":
                round(self.yawn_timer, 2),

            "left_timer":
                round(self.left_timer, 2),

            "right_timer":
                round(self.right_timer, 2),

            "down_timer":
                round(self.down_timer, 2),

            "warning_count":
                self.warning_count,

            "danger_count":
                self.danger_count,

            "emergency_count":
                self.emergency_count,

            "blink_count":
                self.blink_count,

            "yawn_count":
                self.yawn_count,

            "max_eye_closure":
                round(
                    self.max_eye_closure,
                    2
                ),

            "average_fatigue":
                round(
                    self.average_fatigue,
                    2
                ),

            "max_fatigue":
                self.max_fatigue,

            "driving_time":
                round(
                    self.get_driving_time(),
                    1
                )
        }