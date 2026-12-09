
import cv2

# 1. Load Haar Cascade Face Detector
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

# Check classifier
if face_cascade.empty():
    print("Error: Face detector not found")
    exit()

# 2. Open Webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Cannot open camera")
    exit()

print("Face Detection Started")
print("Press Q to exit")

while True:

    # 3. Capture Frame
    ret, frame = cap.read()

    if not ret:
        print("Cannot receive frame")
        break

    # 4. Convert to Grayscale
    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    # 5. Detect Faces
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    # 6. Draw Rectangle
    for (x, y, w, h) in faces:

        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "Face Detected",
            (x, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    # 7. Display Face Count
    cv2.putText(
        frame,
        f"Faces: {len(faces)}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255),
        2
    )

    # 8. Show Camera
    cv2.imshow("Face Detection System", frame)

    # 9. Press Q to Exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 10. Release Resources
cap.release()
cv2.destroyAllWindows()

print("Face Detection Stopped")
