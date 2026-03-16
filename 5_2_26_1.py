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
    "rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|max_delay;0"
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
# 🔴 DEFINE 3 SPEED ZONES
# =========================================================
ZONES = [

    {
        "name": "Z1",
        "points": [
            [811, 366],
            [930, 355],
            [1087, 540],
            [902, 559]
        ],
        "width_m": 8.9,
        "height_m": 27.97
    },

    {
        "name": "Z2",
        "points": [
            [902, 559],
            [1087, 540],
            [1243, 725],
            [993, 752]
        ],
        "width_m": 8.9,
        "height_m": 28.97
    },

    {
        "name": "Z3",
        "points": [
            [993, 752],
            [1243, 725],
            [1480, 1000],
            [1125, 1035]
        ],
        "width_m": 8.9,
        "height_m": 28.97
    }

]

# =========================================================
# PRE-CALCULATE PIXELS PER METER FOR EACH ZONE
# =========================================================
for z in ZONES:

    p = z["points"]

    pixel_w = abs(p[1][0] - p[0][0])
    pixel_h = abs(p[3][1] - p[0][1])

    ppm_x = pixel_w / z["width_m"]
    ppm_y = pixel_h / z["height_m"]

    z["ppm"] = (ppm_x + ppm_y) / 2

# =========================================================
# HELPERS
# =========================================================
def point_in_poly(point, poly):
    return cv2.pointPolygonTest(np.array(poly), point, False) >= 0


def get_zone(point):
    for z in ZONES:
        if point_in_poly(point, z["points"]):
            return z
    return None

# =========================================================
# LOAD MODEL
# =========================================================
model = YOLO(MODEL_PATH)
cap = cv2.VideoCapture(VIDEO_PATH, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

cv2.namedWindow("Speed Zones", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Speed Zones", PREVIEW_W, PREVIEW_H)

# =========================================================
# TRACK STORAGE
# =========================================================
tracks = {}
SMOOTHING_WINDOW = 5

# =========================================================
# LOOP
# =========================================================
while True:

    for _ in range(2):
        cap.grab()

    ret, frame = cap.read()
    if not ret:
        continue

    now = time.time()

    # Draw Zones
    for z in ZONES:
        cv2.polylines(frame,[np.array(z["points"])],True,(255,0,0),2)

    results = model.track(frame, conf=CONF, iou=IOU,
                          persist=True, tracker="bytetrack.yaml")

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            x1,y1,x2,y2 = map(int, box)
            tid = int(track_id)

            cx = int((x1+x2)/2)
            cy = int(y2)
            point = (cx,cy)

            zone = get_zone(point)

            if tid not in tracks:
                tracks[tid] = {
                    "last_point": None,
                    "last_time": None,
                    "speed": 0,
                    "zone": None,
                    "hist": deque(maxlen=SMOOTHING_WINDOW)
                }

            t = tracks[tid]

            if zone is not None:

                if t["zone"] != zone["name"]:
                    t["last_point"] = point
                    t["last_time"] = now
                    t["zone"] = zone["name"]
                    t["hist"].clear()

                else:
                    dt = now - t["last_time"]
                    if dt > 0:

                        px,py = t["last_point"]
                        pix = np.hypot(cx-px, cy-py)

                        meters = pix / zone["ppm"]
                        speed = (meters/dt)*3.6

                        t["hist"].append(speed)
                        t["speed"] = np.mean(t["hist"])

                    t["last_point"] = point
                    t["last_time"] = now

            # DRAW
            color = (0,255,0) if zone else (0,150,255)
            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
            cv2.circle(frame,point,4,(0,0,255),-1)

            txt = f"ID {tid}"
            if zone:
                txt += f" {zone['name']} {t['speed']:.1f} km/h"

            cv2.putText(frame,txt,(x1,y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)

    preview = cv2.resize(frame,(PREVIEW_W,PREVIEW_H))
    cv2.imshow("Speed Zones",preview)

    if cv2.waitKey(1)==27:
        break

cap.release()
cv2.destroyAllWindows()
