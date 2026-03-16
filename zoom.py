import os
import cv2
import time
import numpy as np
from ultralytics import YOLO
from collections import deque
from onvif import ONVIFCamera

# =========================================================
# LOW LATENCY RTSP
# =========================================================
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = (
    "rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|"
    "max_delay;0|probesize;32|analyzeduration;0"
)
cv2.setNumThreads(1)

# =========================================================
# CONFIG
# =========================================================
MODEL_PATH = "high_mast_model_vehicle_detection.pt"
VIDEO_PATH = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"

CONF = 0.4
IOU = 0.5
SPEED_LIMIT = 60  # km/h
ZOOM_TARGET_RATIO = 0.85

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

WARP_W = 600
WARP_H = int(WARP_W * ROI_HEIGHT_M / ROI_WIDTH_M)

src = np.array(ROI_POINTS, dtype=np.float32)
dst = np.array([[0,0],[WARP_W,0],[WARP_W,WARP_H],[0,WARP_H]], dtype=np.float32)

warp_matrix = cv2.getPerspectiveTransform(src, dst)
PIXELS_PER_METER = WARP_W / ROI_WIDTH_M

# =========================================================
# ONVIF PTZ SETUP
# =========================================================
CAMERA_IP = "172.16.13.23"
CAMERA_PORT = 80
USERNAME = "vivek"
PASSWORD = "Vivek@007"

cam = ONVIFCamera(CAMERA_IP, CAMERA_PORT, USERNAME, PASSWORD)
media = cam.create_media_service()
ptz = cam.create_ptz_service()

profile = media.GetProfiles()[0]
token = profile.token

move_request = ptz.create_type('ContinuousMove')
move_request.ProfileToken = token
stop_request = {'ProfileToken': token}

def ptz_move(pan, tilt, zoom):
    move_request.Velocity = {
        'PanTilt': {'x': pan, 'y': tilt},
        'Zoom': {'x': zoom}
    }
    ptz.ContinuousMove(move_request)

def ptz_stop():
    ptz.Stop(stop_request)

def ptz_home():
    ptz_stop()
    try:
        ptz.GotoPreset({'ProfileToken': token, 'PresetToken': '1'})
    except:
        pass

# =========================================================
# LOAD MODEL + STREAM
# =========================================================
model = YOLO(MODEL_PATH)
cap = cv2.VideoCapture(VIDEO_PATH, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# =========================================================
# TRACK STORAGE
# =========================================================
tracks = {}
SMOOTHING_WINDOW = 5
violator_id = None
evidence_done = False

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
    frame_h, frame_w = frame.shape[:2]

    results = model.track(frame, conf=CONF, iou=IOU,
                          persist=True, tracker="bytetrack.yaml")

    cv2.polylines(frame, [np.array(ROI_POINTS)], True, (255,0,0), 2)

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):

            x1, y1, x2, y2 = map(int, box)
            tid = int(track_id)

            cx = int((x1+x2)/2)
            cy = int(y2)

            inside = cv2.pointPolygonTest(
                np.array(ROI_POINTS),(cx,cy),False) >= 0

            pt = np.array([[[cx, cy]]], dtype=np.float32)
            warp_pt = cv2.perspectiveTransform(pt, warp_matrix)[0][0]
            wx, wy = warp_pt

            if tid not in tracks:
                tracks[tid] = {
                    "inside": False,
                    "last_point": None,
                    "last_time": None,
                    "speed": 0,
                    "history": deque(maxlen=SMOOTHING_WINDOW)
                }

            t = tracks[tid]

            if inside and not t["inside"]:
                t["inside"] = True
                t["last_point"] = (wx, wy)
                t["last_time"] = now
                t["history"].clear()

            elif inside and t["inside"]:
                dt = now - t["last_time"]
                if dt > 0:
                    px, py = t["last_point"]
                    pixel_dist = np.hypot(wx-px, wy-py)
                    meters = pixel_dist / PIXELS_PER_METER
                    speed = (meters/dt)*3.6
                    t["history"].append(speed)
                    t["speed"] = np.mean(t["history"])

                t["last_point"] = (wx, wy)
                t["last_time"] = now

            elif not inside:
                t["inside"] = False

            # =============================
            # SPEED VIOLATION LOCK
            # =============================
            if t["speed"] > SPEED_LIMIT and violator_id is None:
                violator_id = tid
                evidence_done = False
                print("🚨 Violation by ID", tid)

            # =============================
            # PTZ CONTROL FOR VIOLATOR
            # =============================
            if violator_id == tid:

                # Centering logic
                error_x = (cx - frame_w/2)/(frame_w/2)
                error_y = (frame_h/2 - cy)/(frame_h/2)

                pan = error_x * 0.6
                tilt = error_y * 0.6

                box_ratio = (x2-x1)/frame_w

                if box_ratio < ZOOM_TARGET_RATIO:
                    zoom = 0.6
                else:
                    zoom = 0
                    if not evidence_done:
                        filename = f"violation_{tid}_{int(time.time())}.jpg"
                        cv2.imwrite(filename, frame)
                        print("📸 Captured:", filename)
                        evidence_done = True
                        ptz_home()
                        violator_id = None

                ptz_move(pan, tilt, zoom)

            color = (0,255,0) if inside else (0,180,255)
            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
            cv2.putText(frame,
                        f"ID {tid} {t['speed']:.1f} km/h",
                        (x1,y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,(255,255,255),2)

    cv2.imshow("PTZ Speed Enforcement", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()