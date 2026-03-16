# import cv2
# import time
# import numpy as np
# from ultralytics import YOLO

# # ===============================
# # CONFIG
# # ===============================
# MODEL_PATH = "best1.pt"
# VIDEO_PATH = "plant_vid_1.mp4"

# PREVIEW_W, PREVIEW_H = 1280, 720
# CONF = 0.4
# IOU = 0.5

# # ===============================
# # ROI CONFIG
# # ===============================
# ROI_POINTS = [
#     (828, 325),
#     (951, 318),
#     (1441, 901),
#     (1107, 937)
# ]

# ROI_WIDTH_M  = 84.4
# ROI_HEIGHT_M = 8.9

# # ===============================
# # PIXEL → METER
# # ===============================
# roi_pixel_width  = abs(ROI_POINTS[1][0] - ROI_POINTS[0][0])
# roi_pixel_height = abs(ROI_POINTS[3][1] - ROI_POINTS[0][1])

# PPM_X = roi_pixel_width / ROI_WIDTH_M
# PPM_Y = roi_pixel_height / ROI_HEIGHT_M
# PIXELS_PER_METER = (PPM_X + PPM_Y) / 2

# # ===============================
# # LOAD MODEL
# # ===============================
# model = YOLO(MODEL_PATH)
# cap = cv2.VideoCapture(VIDEO_PATH)

# cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
# cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

# # ===============================
# # TRACK STORAGE
# # ===============================
# track_history = {}
# speed_history = {}

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     current_time = time.time()

#     results = model.track(
#         frame,
#         conf=CONF,
#         iou=IOU,
#         persist=True,
#         tracker="bytetrack.yaml"
#     )

#     # Draw ROI
#     cv2.polylines(
#         frame,
#         [np.array(ROI_POINTS)],
#         True,
#         (255, 0, 0),
#         2
#     )

#     for r in results:
#         if r.boxes is None or r.boxes.id is None:
#             continue

#         for box, track_id in zip(r.boxes.xyxy, r.boxes.id):
#             x1, y1, x2, y2 = map(int, box)
#             tid = int(track_id)

#             # ✅ CENTER-BOTTOM POINT
#             cx = int((x1 + x2) / 2)
#             cy = int(y2)

#             speed_kmh = 0.0

#             if tid in track_history:
#                 px, py, pt = track_history[tid]

#                 pixel_dist = np.hypot(cx - px, cy - py)
#                 meter_dist = pixel_dist / PIXELS_PER_METER
#                 time_diff = current_time - pt

#                 if time_diff > 0:
#                     speed_mps = meter_dist / time_diff
#                     speed_kmh = speed_mps * 3.6

#                     # smoothing
#                     prev = speed_history.get(tid, speed_kmh)
#                     speed_kmh = 0.7 * prev + 0.3 * speed_kmh
#                     speed_history[tid] = speed_kmh

#             track_history[tid] = (cx, cy, current_time)

#             # Draw box + point
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

#             cv2.putText(
#                 frame,
#                 f"ID {tid} | {speed_kmh:.1f} km/h",
#                 (x1, y1 - 8),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (255, 255, 255),
#                 2
#             )

#     preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
#     cv2.imshow("YOLO Track", preview)

#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()




import cv2
import time
import numpy as np
from ultralytics import YOLO

# ===============================
# CONFIG
# ===============================
MODEL_PATH = "best1.pt"
VIDEO_PATH = "plant_vid_1.mp4"

PREVIEW_W, PREVIEW_H = 1280, 720
CONF = 0.4
IOU = 0.5

# ===============================
# ROI CONFIG
# ===============================
ROI_POINTS = [
    (828, 325),
    (951, 318),
    (1441, 901),
    (1107, 937)
]

ROI_WIDTH_M  = 84.4
ROI_HEIGHT_M = 8.9

# ===============================
# PIXEL → METER
# ===============================
roi_pixel_width  = abs(ROI_POINTS[1][0] - ROI_POINTS[0][0])
roi_pixel_height = abs(ROI_POINTS[3][1] - ROI_POINTS[0][1])

PPM_X = roi_pixel_width / ROI_WIDTH_M
PPM_Y = roi_pixel_height / ROI_HEIGHT_M
PIXELS_PER_METER = (PPM_X + PPM_Y) / 2

# ===============================
# HELPERS
# ===============================
def point_inside_roi(point, roi):
    return cv2.pointPolygonTest(np.array(roi), point, False) >= 0

# ===============================
# LOAD MODEL
# ===============================
model = YOLO(MODEL_PATH)
cap = cv2.VideoCapture(VIDEO_PATH)

cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

# ===============================
# TRACK STORAGE
# ===============================
tracks = {}  
# tid → {
#   inside: bool,
#   entry_time,
#   last_point,
#   pixel_distance,
#   speed_kmh
# }

while True:
    ret, frame = cap.read()
    if not ret:
        break

    now = time.time()

    results = model.track(
        frame,
        conf=CONF,
        iou=IOU,
        persist=True,
        tracker="bytetrack.yaml"
    )

    # Draw ROI
    cv2.polylines(frame, [np.array(ROI_POINTS)], True, (255, 0, 0), 2)

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, track_id in zip(r.boxes.xyxy, r.boxes.id):
            x1, y1, x2, y2 = map(int, box)
            tid = int(track_id)

            # CENTER-BOTTOM
            cx = int((x1 + x2) / 2)
            cy = int(y2)
            point = (cx, cy)

            inside = point_inside_roi(point, ROI_POINTS)

            if tid not in tracks:
                tracks[tid] = {
                    "inside": False,
                    "entry_time": None,
                    "last_point": None,
                    "pixel_distance": 0.0,
                    "speed_kmh": None
                }

            t = tracks[tid]

            # 🔹 ENTER ROI
            if inside and not t["inside"]:
                t["inside"] = True
                t["entry_time"] = now
                t["last_point"] = point
                t["pixel_distance"] = 0.0

            # 🔹 MOVE INSIDE ROI
            elif inside and t["inside"]:
                px, py = t["last_point"]
                dist = np.hypot(cx - px, cy - py)
                t["pixel_distance"] += dist
                t["last_point"] = point

            # 🔹 EXIT ROI → CALCULATE SPEED
            elif not inside and t["inside"]:
                elapsed = now - t["entry_time"]

                if elapsed > 0:
                    meters = t["pixel_distance"] / PIXELS_PER_METER
                    speed_mps = meters / elapsed
                    t["speed_kmh"] = speed_mps * 3.6

                t["inside"] = False

            # ===============================
            # DRAW
            # ===============================
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.circle(frame, point, 5, (0, 0, 255), -1)

            label = f"ID {tid}"
            if t["speed_kmh"] is not None:
                label += f" | {t['speed_kmh']:.1f} km/h"

            cv2.putText(
                frame,
                label,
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
