import os
import cv2
import numpy as np
from ultralytics import YOLO
from collections import deque

# =========================================================
# LOW LATENCY RTSP SETTINGS
# =========================================================
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = (
    "rtsp_transport;tcp|"
    "fflags;nobuffer|"
    "flags;low_delay|"
    "max_delay;0|"
    "stimeout;2000000"
)
cv2.setNumThreads(1)

# =========================================================
# CONFIG
# =========================================================
MODEL_PATH = "best1.pt"
RTSP_URL = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"

CONF = 0.4
IOU = 0.5
FORCED_FPS = 25

PREVIEW_W, PREVIEW_H = 1280, 720

ROI_LENGTH_M = 80
ROI_WIDTH_M  = 8

STATIC_PIXEL_THRESH = 2.5     # 🔥 jitter killer
STATIC_FRAMES = 10            # 🔥 hard lock to zero
MAX_SPEED = 120               # km/h

# =========================================================
# ROI (clockwise)
# =========================================================
roi = np.array([
    [811, 366],
    [943, 355],
    [1393, 897],
    [1083, 948]
], dtype=np.float32)

# =========================================================
# SPEED RAMP (NO JUMP)
# =========================================================
def ramp_speed(prev, target, step=1.0):
    if prev < target:
        return min(prev + step, target)
    elif prev > target:
        return max(prev - step, target)
    return prev

# =========================================================
# READ LATEST FRAME (NO BUFFER)
# =========================================================
def read_latest_frame(cap):
    while True:
        ret = cap.grab()
        if not ret:
            return False, None
        ret, frame = cap.retrieve()
        return ret, frame

# =========================================================
# LOAD MODEL & STREAM
# =========================================================
model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

fps = FORCED_FPS
print(f"[INFO] Forced FPS: {fps}")

# =========================================================
# PERSPECTIVE TRANSFORM
# =========================================================
DST_W = 850   # → 80 meters
DST_H = 90

dst_pts = np.array([
    [0, 0],
    [DST_W, 0],
    [DST_W, DST_H],
    [0, DST_H]
], dtype=np.float32)

warp_matrix = cv2.getPerspectiveTransform(roi, dst_pts)
meters_per_pixel = ROI_LENGTH_M / DST_W

print(f"[INFO] meters_per_pixel = {meters_per_pixel:.4f}")

# =========================================================
# TRACK STORAGE
# =========================================================
prev_position  = {}
speed_buffer   = {}
display_speed  = {}
static_counter = {}

# =========================================================
# WINDOW
# =========================================================
cv2.namedWindow("Live CCTV", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Live CCTV", PREVIEW_W, PREVIEW_H)

# =========================================================
# MAIN LOOP
# =========================================================
while True:
    ret, frame = read_latest_frame(cap)
    if not ret:
        break

    cv2.polylines(frame, [roi.astype(int)], True, (0, 255, 255), 3)

    results = model.track(
        frame,
        persist=True,
        conf=CONF,
        iou=IOU,
        tracker="bytetrack.yaml",
        verbose=False
    )

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, tid in zip(r.boxes.xyxy, r.boxes.id):
            x1, y1, x2, y2 = map(int, box)
            tid = int(tid)

            cx = int((x1 + x2) / 2)
            cy = int(y2)

            if cv2.pointPolygonTest(roi, (cx, cy), False) < 0:
                continue

            pt = np.array([[[cx, cy]]], dtype=np.float32)
            warped_pt = cv2.perspectiveTransform(pt, warp_matrix)[0][0]

            measured_speed = 0.0

            if tid in prev_position:
                dx = warped_pt[0] - prev_position[tid][0]   # 🔥 forward only
                pixel_dist = abs(dx)

                if pixel_dist < STATIC_PIXEL_THRESH:
                    static_counter[tid] = static_counter.get(tid, 0) + 1
                else:
                    static_counter[tid] = 0

                if static_counter[tid] >= STATIC_FRAMES:
                    measured_speed = 0.0
                    speed_buffer[tid] = deque(maxlen=3)  # 🔥 clear ghost motion
                else:
                    meter_dist = pixel_dist * meters_per_pixel
                    speed_mps = meter_dist * fps
                    measured_speed = speed_mps * 3.6

                if measured_speed > MAX_SPEED:
                    measured_speed = 0.0

                if tid not in speed_buffer:
                    speed_buffer[tid] = deque(maxlen=3)

                speed_buffer[tid].append(measured_speed)
                measured_speed = sum(speed_buffer[tid]) / len(speed_buffer[tid])

            prev_position[tid] = warped_pt

            if tid not in display_speed:
                display_speed[tid] = measured_speed

            if measured_speed == 0.0:
                display_speed[tid] = 0.0
            else:
                display_speed[tid] = ramp_speed(
                    display_speed[tid],
                    measured_speed,
                    step=1.0
                )

            final_speed = display_speed[tid]

            # DRAW
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

            cv2.putText(
                frame,
                f"ID {tid} | {final_speed:.0f} km/h",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

    preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
    cv2.imshow("Live CCTV", preview)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
