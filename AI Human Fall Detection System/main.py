
import cv2
import mediapipe as mp
import math
import time
import winsound

# ==========================================
# AI HUMAN FALL DETECTION SYSTEM
# Python + OpenCV + MediaPipe
# ==========================================

CAMERA_ID = 0

FALL_ANGLE = 55
FALL_DELAY = 1.5
RECOVERY_DELAY = 2.0

WINDOW_NAME = "AI Fall Detection System"

# ==========================================
# MEDIAPIPE POSE
# ==========================================

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6,
    model_complexity=1
)

# ==========================================
# CAMERA
# ==========================================

cap = cv2.VideoCapture(CAMERA_ID)

# Set camera resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Create fullscreen window
cv2.namedWindow(
    WINDOW_NAME,
    cv2.WINDOW_NORMAL
)

cv2.setWindowProperty(
    WINDOW_NAME,
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)

# ==========================================
# VARIABLES
# ==========================================

fall_start = None
recovery_start = None

fall_detected = False
alarm_played = False

# ==========================================
# CALCULATE BODY ANGLE
# ==========================================

def calculate_angle(shoulder, hip):

    dx = shoulder[0] - hip[0]
    dy = shoulder[1] - hip[1]

    angle = math.degrees(
        math.atan2(abs(dx), abs(dy))
    )

    return angle


# ==========================================
# START SYSTEM
# ==========================================

print("================================")
print("AI HUMAN FALL DETECTION SYSTEM")
print("================================")
print("Camera starting...")
print("Press Q to quit")

if not cap.isOpened():

    print("ERROR: Cannot access webcam")
    exit()


# ==========================================
# MAIN LOOP
# ==========================================

while cap.isOpened():

    ret, frame = cap.read()

    if not ret:

        print("Cannot read camera frame")
        break

    # Mirror camera
    frame = cv2.flip(frame, 1)

    height, width, _ = frame.shape

    # Convert image
    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    # AI Pose Detection
    results = pose.process(rgb)

    status = "NO PERSON DETECTED"
    color = (150, 150, 150)

    angle = 0

    # ==================================
    # PERSON DETECTION
    # ==================================

    if results.pose_landmarks:

        landmarks = results.pose_landmarks.landmark

        # Body landmarks
        left_shoulder = landmarks[
            mp_pose.PoseLandmark.LEFT_SHOULDER.value
        ]

        right_shoulder = landmarks[
            mp_pose.PoseLandmark.RIGHT_SHOULDER.value
        ]

        left_hip = landmarks[
            mp_pose.PoseLandmark.LEFT_HIP.value
        ]

        right_hip = landmarks[
            mp_pose.PoseLandmark.RIGHT_HIP.value
        ]

        # Check landmark visibility
        visibility = min(
            left_shoulder.visibility,
            right_shoulder.visibility,
            left_hip.visibility,
            right_hip.visibility
        )

        if visibility > 0.5:

            # Calculate shoulder center
            shoulder = (
                (left_shoulder.x + right_shoulder.x) / 2,
                (left_shoulder.y + right_shoulder.y) / 2
            )

            # Calculate hip center
            hip = (
                (left_hip.x + right_hip.x) / 2,
                (left_hip.y + right_hip.y) / 2
            )

            # Convert to pixel coordinates
            shoulder_px = (
                int(shoulder[0] * width),
                int(shoulder[1] * height)
            )

            hip_px = (
                int(hip[0] * width),
                int(hip[1] * height)
            )

            # Calculate torso angle
            angle = calculate_angle(
                shoulder,
                hip
            )

            # Body center position
            body_center_y = (
                shoulder[1] + hip[1]
            ) / 2

            # ==================================
            # FALL DETECTION
            # ==================================

            is_falling = (
                angle > FALL_ANGLE
                and body_center_y > 0.40
            )

            if is_falling:

                recovery_start = None

                if fall_start is None:
                    fall_start = time.time()

                elapsed = time.time() - fall_start

                if elapsed >= FALL_DELAY:

                    fall_detected = True

                    status = "FALL DETECTED!"
                    color = (0, 0, 255)

                    if not alarm_played:

                        winsound.Beep(1500, 700)
                        alarm_played = True

                else:

                    status = "POSSIBLE FALL"
                    color = (0, 165, 255)

            else:

                fall_start = None

                if fall_detected:

                    if recovery_start is None:
                        recovery_start = time.time()

                    if time.time() - recovery_start >= RECOVERY_DELAY:

                        fall_detected = False
                        alarm_played = False
                        recovery_start = None

                if not fall_detected:

                    status = "NORMAL"
                    color = (0, 255, 0)

                else:

                    status = "FALL DETECTED!"
                    color = (0, 0, 255)

            # ==================================
            # DRAW AI SKELETON
            # ==================================

            mp_draw.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS
            )

            # Draw torso line
            cv2.line(
                frame,
                shoulder_px,
                hip_px,
                (255, 255, 0),
                3
            )

            # Display angle
            cv2.putText(
                frame,
                f"Torso Angle: {angle:.1f} deg",
                (30, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (255, 255, 255),
                2
            )

    else:

        fall_start = None
        recovery_start = None

        # Reset alarm state if person disappears
        if fall_detected:
            status = "FALL DETECTED!"
            color = (0, 0, 255)

    # ==================================
    # DISPLAY STATUS PANEL
    # ==================================

    cv2.rectangle(
        frame,
        (10, 10),
        (width - 10, 75),
        (30, 30, 30),
        -1
    )

    cv2.putText(
        frame,
        status,
        (30, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        color,
        3
    )

    # Project title
    cv2.putText(
        frame,
        "AI HUMAN FALL DETECTION SYSTEM",
        (30, height - 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )

    # ==================================
    # FULLSCREEN DISPLAY
    # ==================================

    cv2.imshow(
        WINDOW_NAME,
        frame
    )

    # Press Q to quit
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break

    # Press F to toggle fullscreen
    if key == ord('f'):

        current = cv2.getWindowProperty(
            WINDOW_NAME,
            cv2.WND_PROP_FULLSCREEN
        )

        if current == cv2.WINDOW_FULLSCREEN:

            cv2.setWindowProperty(
                WINDOW_NAME,
                cv2.WND_PROP_FULLSCREEN,
                cv2.WINDOW_NORMAL
            )

        else:

            cv2.setWindowProperty(
                WINDOW_NAME,
                cv2.WND_PROP_FULLSCREEN,
                cv2.WINDOW_FULLSCREEN
            )


# ==========================================
# CLOSE SYSTEM
# ==========================================

cap.release()

pose.close()

cv2.destroyAllWindows()

print("================================")
print("AI SYSTEM STOPPED")
print("================================")
