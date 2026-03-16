import os
import cv2
import time
import numpy as np
from ultralytics import YOLO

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

# ---- SPEED ENGINE ----
FPS_ASSUMED = 25
DT = 1 / FPS_ASSUMED
EMA_ALPHA = 0.25
STEP_CHANGE = 0.8

# ---- MOVEMENT ----
PIXEL_MIN_MOVE = 2
PIXEL_STOP_SNAP = 0.8

# ---- STOP LOGIC ----
STOP_FRAME_THRESHOLD = 5
STOP_HARD_THRESHOLD = 12

# ---- TRACK ----
TRACK_TIMEOUT = 1.2

# =========================================================
# ZONES
# =========================================================
ZONES = [
    {"name":"Z1","points":[[811,366],[930,355],[1087,540],[902,559]],"width_m":8.9,"height_m":27.97},
    {"name":"Z2","points":[[902,559],[1087,540],[1243,725],[993,752]],"width_m":8.9,"height_m":28.97},
    {"name":"Z3","points":[[993,752],[1243,725],[1480,1000],[1125,1035]],"width_m":8.9,"height_m":28.97},
]

# =========================================================
# PIXELS PER METER
# =========================================================
for z in ZONES:
    p = z["points"]
    pixel_w = abs(p[1][0] - p[0][0])
    pixel_h = abs(p[3][1] - p[0][1])
    z["ppm"] = ((pixel_w/z["width_m"]) + (pixel_h/z["height_m"])) / 2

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

def step_speed(current, target):
    if abs(current-target) < STEP_CHANGE:
        return target
    return current + STEP_CHANGE if current < target else current - STEP_CHANGE

# =========================================================
# LOAD MODEL
# =========================================================
model = YOLO(MODEL_PATH)
cap = cv2.VideoCapture(VIDEO_PATH, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

cv2.namedWindow("Smart Industrial Speed", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Smart Industrial Speed", PREVIEW_W, PREVIEW_H)

# =========================================================
# TRACK STORE
# =========================================================
tracks = {}

# =========================================================
# LOOP
# =========================================================
while True:

    now = time.time()

    for _ in range(2):
        cap.grab()

    ret, frame = cap.read()
    if not ret:
        continue

    for z in ZONES:
        cv2.polylines(frame,[np.array(z["points"])],True,(255,0,0),2)

    results = model.track(frame, conf=CONF, iou=IOU,
                          persist=True, tracker="bytetrack.yaml")

    active_ids = set()

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            tid = int(track_id)
            active_ids.add(tid)

            x1,y1,x2,y2 = map(int, box)
            cx = int((x1+x2)/2)
            cy = int(y2)
            point = (cx,cy)

            zone = get_zone(point)

            if tid not in tracks:
                tracks[tid] = {
                    "last_point": None,
                    "ema_speed": 0,
                    "display_speed": 0,
                    "zone": None,
                    "stop_frames": 0,
                    "last_seen": now
                }

            t = tracks[tid]
            t["last_seen"] = now

            if zone is not None:

                if t["zone"] != zone["name"]:
                    t["zone"] = zone["name"]
                    t["last_point"] = point
                    t["ema_speed"] *= 0.97

                else:
                    if t["last_point"] is not None:

                        px,py = t["last_point"]
                        pix = np.hypot(cx-px, cy-py)

                        # ===============================
                        # MOVING
                        # ===============================
                        if pix > PIXEL_MIN_MOVE:

                            t["stop_frames"] = 0

                            meters = pix / zone["ppm"]
                            inst_speed = (meters / DT) * 3.6

                            if t["ema_speed"] == 0:
                                t["ema_speed"] = inst_speed
                            else:
                                t["ema_speed"] = (
                                    (1-EMA_ALPHA)*t["ema_speed"]
                                    + EMA_ALPHA*inst_speed
                                )

                        # ===============================
                        # STOP DETECTION
                        # ===============================
                        else:
                            t["stop_frames"] += 1

                            # Soft decay
                            if t["stop_frames"] > STOP_FRAME_THRESHOLD:
                                t["ema_speed"] *= 0.75

                            # Hard decay
                            if t["stop_frames"] > STOP_HARD_THRESHOLD:
                                t["ema_speed"] *= 0.5

                            # Snap to zero
                            if pix < PIXEL_STOP_SNAP and t["stop_frames"] > STOP_FRAME_THRESHOLD:
                                t["ema_speed"] = 0

                        t["display_speed"] = step_speed(
                            t["display_speed"],
                            t["ema_speed"]
                        )

                    t["last_point"] = point

            # DRAW
            color = (0,255,0) if zone else (0,150,255)
            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
            cv2.circle(frame,point,4,(0,0,255),-1)

            txt = f"ID {tid}"
            if zone:
                txt += f" {zone['name']} {t['display_speed']:.1f} km/h"

            cv2.putText(frame,txt,(x1,y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)

    # CLEAN LOST TRACKS
    remove_ids = []
    for tid, t in tracks.items():
        if now - t["last_seen"] > TRACK_TIMEOUT:
            remove_ids.append(tid)

    for tid in remove_ids:
        del tracks[tid]

    preview = cv2.resize(frame,(PREVIEW_W,PREVIEW_H))
    cv2.imshow("Smart Industrial Speed", preview)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
