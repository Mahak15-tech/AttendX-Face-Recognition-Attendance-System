import cv2

CAMERA_URL = "http://10.47.84.101:8080/video"

print("Connecting to phone camera...")

cap = cv2.VideoCapture(CAMERA_URL)

if not cap.isOpened():
    print("❌ Could not connect to camera")
    raise SystemExit

print("✅ Phone camera connected!")

while True:
    ret, frame = cap.read()

    if not ret:
        print("❌ Failed to receive frame")
        break

    cv2.imshow("AttendX - Phone Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()