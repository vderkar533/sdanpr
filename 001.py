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

CONF = 0.4
IOU = 0.5

PREVIEW_W, PREVIEW_H = 1280, 720

# =========================================================
# ROI CONFIG (YOUR NEW ROI)
# =========================================================
ROI_POINTS = [
    [811, 366],
    [930, 355],
    [1400, 910],
    [1083, 945]
]

ROI_WIDTH_M  = 84.4
ROI_HEIGHT_M = 8.9

# =========================================================
# WARP CONFIG (FOR LARGE WIDTH ROI)
# =========================================================
WARP_W = 2000
WARP_H = int(WARP_W * ROI_HEIGHT_M / ROI_WIDTH_M)

# =========================================================
# PERSPECTIVE MATRIX
# =========================================================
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
cv2.namedWindow("Camera View", cv2.WINDOW_NORMAL)
cv2.namedWindow("Warped Top View", cv2.WINDOW_NORMAL)

# =========================================================
# TRACK STORAGE
# =========================================================
tracks = {}
SMOOTHING_WINDOW = 5

# =========================================================
# MAIN LOOP
# =========================================================
while True:

    # Drop old frames for low latency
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

    # Draw ROI
    cv2.polylines(frame, [np.array(ROI_POINTS)], True, (255,0,0), 2)

    # Warp top view
    warped = cv2.warpPerspective(frame, warp_matrix, (WARP_W, WARP_H))

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            x1,y1,x2,y2 = map(int, box)
            tid = int(track_id)

            cx = int((x1+x2)/2)
            cy = int(y2)

            cam_point = (cx,cy)
            inside = point_inside_roi(cam_point, ROI_POINTS)

            # Convert to warped coordinates
            pt = np.array([[[cx,cy]]], dtype=np.float32)
            warp_pt = cv2.perspectiveTransform(pt, warp_matrix)[0][0]

            wx, wy = int(warp_pt[0]), int(warp_pt[1])
            warp_point = (wx, wy)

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
                t["last_point"] = warp_point
                t["last_time"] = now
                t["speed_history"].clear()

            # MOVE INSIDE ROI
            elif inside and t["inside"]:

                px, py = t["last_point"]
                dt = now - t["last_time"]

                if dt > 0:
                    pixel_dist = np.hypot(wx-px, wy-py)
                    meters = pixel_dist / PIXELS_PER_METER
                    speed = (meters/dt)*3.6

                    t["speed_history"].append(speed)
                    t["speed_kmh"] = np.mean(t["speed_history"])

                t["last_point"] = warp_point
                t["last_time"] = now

            # EXIT ROI
            elif not inside and t["inside"]:
                t["inside"] = False

            # Draw camera view
            color = (0,255,0) if inside else (0,180,255)
            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
            cv2.circle(frame, cam_point,4,(0,0,255),-1)

            label = f"ID {tid}"
            if inside:
                label += f" | {t['speed_kmh']:.1f} km/h"

            cv2.putText(frame,label,(x1,y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)

            # Draw warped view
            if 0 <= wx < WARP_W and 0 <= wy < WARP_H:
                cv2.circle(warped,(wx,wy),4,(0,255,0),-1)

    cv2.imshow("Camera View", cv2.resize(frame,(PREVIEW_W,PREVIEW_H)))
    cv2.imshow("Warped Top View", warped)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
