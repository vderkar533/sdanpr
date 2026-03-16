import os
import cv2
import time
import numpy as np
from ultralytics import YOLO
from collections import deque

# =========================================================
# 🔴 LOW LATENCY RTSP SETTINGS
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
# 🔴 DEFINE 5 ROI PATCHES
# =========================================================
ROIS = [

    # Patch 1
    {                   #bl         #br         #tl             #tr
        "points": [(1143, 1056), (1483, 1006), (1381, 883), (1074, 913)],
        "width_m": 24.4,
        "height_m": 8.9
    },

    # Patch 2
    {
        "points": [(1044, 832), (1321, 808), (1209, 673), (979, 699)],
        "width_m": 24.4,
        "height_m": 8.9
    },

    # Patch 3
    {
        "points": [(975, 694), (1206, 664), (1068, 508), (891, 522)],
        "width_m": 24.4,
        "height_m": 8.9
    },

    # Patch 4
    {
        "points": [(877, 493), (1039, 477), (960, 378), (825, 388)],
        "width_m": 24.4,
        "height_m": 8.9
    },

    # Patch 5
    {
        "points": [(817, 373), (942, 367), (868, 292), (772, 297)],
        "width_m": 24.4,
        "height_m": 8.9
    }
]

# =========================================================
# PIXEL → METER CALC FOR EACH ROI
# =========================================================
for roi in ROIS:

    pts = roi["points"]

    pixel_w = abs(pts[1][0] - pts[0][0])
    pixel_h = abs(pts[3][1] - pts[0][1])

    ppm_x = pixel_w / roi["width_m"]
    ppm_y = pixel_h / roi["height_m"]

    roi["ppm"] = (ppm_x + ppm_y) / 2

# =========================================================
# HELPERS
# =========================================================
def point_inside_roi(point, roi_points):
    return cv2.pointPolygonTest(np.array(roi_points), point, False) >= 0

# =========================================================
# LOAD MODEL + RTSP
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

    # Draw all ROI patches
    for roi in ROIS:
        cv2.polylines(frame,[np.array(roi["points"])],True,(255,0,0),2)

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            x1,y1,x2,y2 = map(int,box)
            tid = int(track_id)

            cx = int((x1+x2)/2)
            cy = int(y2)
            point = (cx,cy)

            if tid not in tracks:
                tracks[tid] = {}

            # 🔴 CHECK EACH ROI
            for roi_index, roi in enumerate(ROIS):

                roi_key = f"roi_{roi_index}"

                if roi_key not in tracks[tid]:
                    tracks[tid][roi_key] = {
                        "inside": False,
                        "last_point": None,
                        "last_time": None,
                        "speed_kmh": 0,
                        "history": deque(maxlen=SMOOTHING_WINDOW)
                    }

                t = tracks[tid][roi_key]
                inside = point_inside_roi(point, roi["points"])

                # ENTER
                if inside and not t["inside"]:
                    t["inside"] = True
                    t["last_point"] = point
                    t["last_time"] = now
                    t["history"].clear()

                # MOVE
                elif inside and t["inside"]:
                    px,py = t["last_point"]
                    dt = now - t["last_time"]

                    if dt > 0:
                        pixel_dist = np.hypot(cx-px, cy-py)
                        meters = pixel_dist / roi["ppm"]
                        speed = (meters/dt)*3.6

                        t["history"].append(speed)
                        t["speed_kmh"] = np.mean(t["history"])

                    t["last_point"] = point
                    t["last_time"] = now

                # EXIT
                elif not inside and t["inside"]:
                    t["inside"] = False

                # DRAW SPEED IF INSIDE
                if inside:
                    cv2.putText(
                        frame,
                        f"P{roi_index+1}:{t['speed_kmh']:.1f}",
                        (x1, y1-25-(roi_index*18)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (0,255,255),
                        2
                    )

            # Draw box
            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
            cv2.circle(frame,point,4,(0,0,255),-1)
            cv2.putText(frame,f"ID {tid}",(x1,y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)

    preview = cv2.resize(frame,(PREVIEW_W,PREVIEW_H))
    cv2.imshow("YOLO Track",preview)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
