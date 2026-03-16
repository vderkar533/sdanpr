import cv2
from ultralytics import YOLO

# ===============================
# CONFIG
# ===============================
MODEL_PATH = "best1.pt"     # or yolov8n.pt
#VIDEO_PATH = "plant_vid_1.mp4"
VIDEO_PATH = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"
PREVIEW_W, PREVIEW_H = 1280, 720

CONF = 0.4
IOU = 0.5

# ===============================
# LOAD MODEL
# ===============================
model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(VIDEO_PATH)

cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 🔥 TRACK instead of DETECT
    results = model.track(
        frame,
        conf=CONF,
        iou=IOU,
        persist=True,
        tracker="bytetrack.yaml"
    )

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):
            x1, y1, x2, y2 = map(int, box)
            tid = int(track_id)

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"ID {tid}",
                (x1, y1 - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

    preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
    cv2.imshow("YOLO Track", preview)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
