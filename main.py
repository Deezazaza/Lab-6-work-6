
import cv2
import numpy as np

# 1. Check OpenCV version
print("OpenCV Version:", cv2.__version__)
print("NumPy Version:", np.__version__)

# 2. Create a black image
width = 640
height = 480

image = np.zeros((height, width, 3), dtype=np.uint8)

# 3. Draw a green rectangle
cv2.rectangle(
    image,
    (100, 100),
    (540, 380),
    (0, 255, 0),
    3
)

# 4. Draw a red circle
cv2.circle(
    image,
    (320, 240),
    70,
    (0, 0, 255),
    -1
)

# 5. Add text
cv2.putText(
    image,
    "HELLO OPENCV",
    (150, 60),
    cv2.FONT_HERSHEY_SIMPLEX,
    1,
    (255, 255, 255),
    2
)

# 6. Display image
cv2.imshow("OpenCV Test", image)

# 7. Wait for keyboard input
cv2.waitKey(0)

# 8. Close windows
cv2.destroyAllWindows()
