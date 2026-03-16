import os
import cv2
import time
import numpy as np
from ultralytics import YOLO
from collections import deque

# =========================================================
# LOW LATENCY RTSP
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
# ROI (SOURCE POINTS FROM CAMERA IMAGE)
# =========================================================
ROI_POINTS = np.float32([
    [811, 366],
    [930, 355],
    [1400, 910],
    [1083, 945]
])

# =========================================================
# REAL WORLD SIZE
# =========================================================
ROI_WIDTH_M = 84.4
ROI_HEIGHT_M = 8.9

# =========================================================
# WARP OUTPUT SIZE (Bird View)
# =========================================================
WARP_W = 800
WARP_H = 200

DST_POINTS = np.float32([
    [0, 0],
    [WARP_W, 0],
    [WARP_W, WARP_H],
    [0, WARP_H]
])

warp_matrix = cv2.getPerspectiveTransform(ROI_POINTS, DST_POINTS)

PIXELS_PER_METER_X = WARP_W / ROI_WIDTH_M
PIXELS_PER_METER_Y = WARP_H / ROI_HEIGHT_M
PIXELS_PER_METER = (PIXELS_PER_METER_X + PIXELS_PER_METER_Y) / 2

# =========================================================
# HELPERS
# =========================================================
def warp_point(point):
    p = np.array([[point]], dtype=np.float32)
    warped = cv2.perspectiveTransform(p, warp_matrix)
    return tuple(warped[0][0])

def point_inside_roi(point, roi):
    return cv2.pointPolygonTest(np.array(roi, dtype=np.int32), point, False) >= 0

# =========================================================
# LOAD MODEL + STREAM
# =========================================================
model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(VIDEO_PATH, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# =========================================================
# WINDOW
# =========================================================
cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

# =========================================================
# TRACK STORAGE
# =========================================================
tracks = {}
SMOOTHING_WINDOW = 5

# =========================================================
# MAIN LOOP
# =========================================================
while True:

    for _ in range(2):
        cap.grab()

    ret, frame = cap.read()
    if not ret:
        continue

    now = time.time()

    results = model.track(
        frame,
        conf=CONF,
        iou=IOU,
        persist=True,
        tracker="bytetrack.yaml"
    )

    cv2.polylines(frame, [ROI_POINTS.astype(int)], True, (255, 0, 0), 2)

    for r in results:

        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            x1, y1, x2, y2 = map(int, box)
            tid = int(track_id)

            cx = int((x1 + x2) / 2)
            cy = int(y2)
            point = (cx, cy)

            inside = point_inside_roi(point, ROI_POINTS)

            if tid not in tracks:
                tracks[tid] = {
                    "inside": False,
                    "last_point": None,
                    "last_time": None,
                    "speed_kmh": 0,
                    "speed_history": deque(maxlen=SMOOTHING_WINDOW)
                }

            t = tracks[tid]

            # ENTER ROI
            if inside and not t["inside"]:
                t["inside"] = True
                t["last_point"] = warp_point(point)
                t["last_time"] = now
                t["speed_history"].clear()

            # MOVE INSIDE ROI
            elif inside and t["inside"]:

                warped_now = warp_point(point)

                px, py = t["last_point"]
                dt = now - t["last_time"]

                if dt > 0:
                    pixel_dist = np.hypot(
                        warped_now[0] - px,
                        warped_now[1] - py
                    )

                    meters = pixel_dist / PIXELS_PER_METER
                    speed_kmh = (meters / dt) * 3.6

                    t["speed_history"].append(speed_kmh)
                    t["speed_kmh"] = np.mean(t["speed_history"])

                t["last_point"] = warped_now
                t["last_time"] = now

            # EXIT ROI
            elif not inside and t["inside"]:
                t["inside"] = False

            # DRAW
            color = (0,255,0) if inside else (0,180,255)

            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
            cv2.circle(frame, point,4,(0,0,255),-1)

            label = f"ID {tid}"
            if inside:
                label += f" | {t['speed_kmh']:.1f} km/h"

            cv2.putText(frame,label,(x1,y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)

    preview = cv2.resize(frame,(PREVIEW_W,PREVIEW_H))
    cv2.imshow("YOLO Track",preview)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
