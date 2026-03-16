import cv2
import os

os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"

VIDEO_PATH = "rtsp://vivek:Vivek007@172.16.13.23:554/Streaming/Channels/102"

cap = cv2.VideoCapture(VIDEO_PATH, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("❌ Connection failed")
    exit()

print("✅ Connected")

while True:
    ret, frame = cap.read()

    if not ret:
        print("⚠️ Frame drop")
        continue

    cv2.imshow("Hikvision Feed", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()