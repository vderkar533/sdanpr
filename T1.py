import os
import cv2
import time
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
    "probesize;32|"
    "analyzeduration;0"
)

cv2.setNumThreads(1)

# =========================================================
# CONFIG
# =========================================================
MODEL_PATH = "best1.pt"
VIDEO_PATH = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"

PREVIEW_W, PREVIEW_H = 1280, 720
CONF = 0.4
IOU = 0.5

# =========================================================
# ROI CONFIG
# =========================================================
ROI_POINTS = [
    [967, 696],
    [1204, 673],
    [1390, 901],
    [1078, 940]
]

ROI_WIDTH_M  = 18.7
ROI_HEIGHT_M = 8.9

# =========================================================
# WARP CONFIG
# =========================================================
WARP_W = 600
WARP_H = int(WARP_W * ROI_HEIGHT_M / ROI_WIDTH_M)

src = np.array(ROI_POINTS, dtype=np.float32)

dst = np.array([
    [0, 0],
    [WARP_W, 0],
    [WARP_W, WARP_H],
    [0, WARP_H]
], dtype=np.float32)

warp_matrix = cv2.getPerspectiveTransform(src, dst)

PIXELS_PER_METER = WARP_W / ROI_WIDTH_M

# =========================================================
# SPEED FILTER CONFIG
# =========================================================
SMOOTHING_WINDOW = 10
EMA_ALPHA = 0.35
MIN_DT = 0.05
MAX_ACCEL = 12

# =========================================================
# HELPERS
# =========================================================
def point_inside_roi(point, roi):
    return cv2.pointPolygonTest(np.array(roi), point, False) >= 0

# =========================================================
# LOAD MODEL
# =========================================================
model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(VIDEO_PATH, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# =========================================================
# WINDOWS
# =========================================================
cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

cv2.namedWindow("Warped ROI", cv2.WINDOW_NORMAL)

# =========================================================
# TRACK STORAGE
# =========================================================
tracks = {}

# =========================================================
# MAIN LOOP
# =========================================================
while True:

    # Drop buffered frames
    for _ in range(2):
        cap.grab()

    ret, frame = cap.read()
    if not ret:
        continue

    now = time.perf_counter()

    results = model.track(
        frame,
        conf=CONF,
        iou=IOU,
        persist=True,
        tracker="bytetrack.yaml"
    )

    cv2.polylines(frame, [np.array(ROI_POINTS)], True, (255, 0, 0), 2)

    warped = cv2.warpPerspective(frame, warp_matrix, (WARP_W, WARP_H))

    for r in results:

        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            x1, y1, x2, y2 = map(float, box)
            tid = int(track_id)

            # Subpixel precision
            cx = (x1 + x2) / 2.0
            cy = y2
            cam_point = (int(cx), int(cy))

            inside = point_inside_roi(cam_point, ROI_POINTS)

            # Warp transform
            pt = np.array([[[cx, cy]]], dtype=np.float32)
            warp_pt = cv2.perspectiveTransform(pt, warp_matrix)[0][0]
            wx, wy = float(warp_pt[0]), float(warp_pt[1])
            warp_point = (wx, wy)

            if tid not in tracks:
                tracks[tid] = {
                    "inside": False,
                    "last_point": None,
                    "last_time": None,
                    "speed_kmh": 0.0,
                    "ema_speed": 0.0,
                    "speed_history": deque(maxlen=SMOOTHING_WINDOW)
                }

            t = tracks[tid]

            # ENTER ROI
            if inside and not t["inside"]:
                t["inside"] = True
                t["last_point"] = warp_point
                t["last_time"] = now
                t["speed_history"].clear()

            # MOVE INSIDE ROI
            elif inside and t["inside"]:

                px, py = t["last_point"]
                dt = now - t["last_time"]

                if dt > MIN_DT:

                    pixel_dist = np.hypot(wx - px, wy - py)
                    meters = pixel_dist / PIXELS_PER_METER
                    raw_speed = (meters / dt) * 3.6

                    # Acceleration clamp
                    if len(t["speed_history"]) > 0:
                        last = t["speed_history"][-1]
                        if abs(raw_speed - last) > MAX_ACCEL:
                            raw_speed = last + np.sign(raw_speed - last) * MAX_ACCEL

                    # Median filter
                    t["speed_history"].append(raw_speed)
                    median_speed = np.median(t["speed_history"])

                    # EMA smoothing
                    t["ema_speed"] = (
                        EMA_ALPHA * median_speed +
                        (1 - EMA_ALPHA) * t["ema_speed"]
                    )

                    t["speed_kmh"] = t["ema_speed"]

                t["last_point"] = warp_point
                t["last_time"] = now

            # EXIT ROI
            elif not inside and t["inside"]:
                t["inside"] = False

            # DRAW CAMERA VIEW
            color = (0,255,0) if inside else (0,180,255)

            cv2.rectangle(frame,
                          (int(x1), int(y1)),
                          (int(x2), int(y2)),
                          color, 2)

            cv2.circle(frame, cam_point, 4, (0,0,255), -1)

            # SPEED ONLY LABEL
            label = ""
            if inside:
                label = f"{t['speed_kmh']:.1f} km/h"

            if label != "":
                cv2.putText(frame,
                            label,
                            (int(x1), int(y1)-8),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0,0,255),
                            2)

            # DRAW WARP VIEW
            if 0 <= wx < WARP_W and 0 <= wy < WARP_H:
                cv2.circle(warped,
                           (int(wx), int(wy)),
                           4,
                           (0,255,0),
                           -1)

    preview = cv2.resize(frame,(PREVIEW_W,PREVIEW_H))
    cv2.imshow("YOLO Track",preview)
    cv2.imshow("Warped ROI", warped)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
