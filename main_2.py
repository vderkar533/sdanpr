# # # # import cv2
# # # # import numpy as np
# # # # import time
# # # # from ultralytics import YOLO

# # # # # ===============================
# # # # # CONFIG
# # # # # ===============================
# # # # MODEL_PATH = "best.pt"       # or yolov8n.pt
# # # # VIDEO_PATH = "plant_vid_1.mp4"

# # # # PREVIEW_W, PREVIEW_H = 1280, 720
# # # # CONF = 0.4
# # # # IOU = 0.5

# # # # # ---- REAL WORLD SIZE (meters) ----
# # # # ROI_LENGTH_M = 80   # road length
# # # # ROI_WIDTH_M  = 8    # road width

# # # # # ===============================
# # # # # ROI POINTS (YOUR INPUT)
# # # # # ===============================
# # # # roi_pts = np.array([
# # # #     [826, 327],
# # # #     [951, 318],
# # # #     [1452, 912],
# # # #     [1111, 949]
# # # # ], dtype=np.float32)

# # # # # ===============================
# # # # # LOAD MODEL
# # # # # ===============================
# # # # model = YOLO(MODEL_PATH)

# # # # cap = cv2.VideoCapture(VIDEO_PATH)

# # # # fps = cap.get(cv2.CAP_PROP_FPS)
# # # # print(f"[INFO] Video FPS: {fps:.2f}")

# # # # # ===============================
# # # # # PERSPECTIVE TRANSFORM
# # # # # ===============================
# # # # # destination = top-down rectangle
# # # # dst_width_px  = 800   # arbitrary resolution
# # # # dst_height_px = 80    # keeps ratio 80m x 8m

# # # # dst_pts = np.array([
# # # #     [0, 0],
# # # #     [dst_width_px, 0],
# # # #     [dst_width_px, dst_height_px],
# # # #     [0, dst_height_px]
# # # # ], dtype=np.float32)

# # # # M = cv2.getPerspectiveTransform(roi_pts, dst_pts)

# # # # # ===============================
# # # # # METERS PER PIXEL
# # # # # ===============================
# # # # meters_per_pixel = ROI_LENGTH_M / dst_width_px

# # # # """
# # # # Meter-per-pixel calculation:
# # # # ROI real length = 80 meters
# # # # Warped ROI pixel width = 800 pixels

# # # # meters_per_pixel = 80 / 800 = 0.1 m per pixel
# # # # """

# # # # print(f"[INFO] Meters per pixel: {meters_per_pixel:.4f}")

# # # # # ===============================
# # # # # TRACK STORAGE
# # # # # ===============================
# # # # prev_positions = {}
# # # # prev_times = {}

# # # # # ===============================
# # # # # WINDOW
# # # # # ===============================
# # # # cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
# # # # cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

# # # # # ===============================
# # # # # MAIN LOOP
# # # # # ===============================
# # # # while True:
# # # #     ret, frame = cap.read()
# # # #     if not ret:
# # # #         break

# # # #     h, w = frame.shape[:2]

# # # #     # Draw ROI (yellow)
# # # #     cv2.polylines(
# # # #         frame,
# # # #         [roi_pts.astype(int)],
# # # #         True,
# # # #         (0, 255, 255),
# # # #         3
# # # #     )

# # # #     # YOLO TRACK
# # # #     results = model.track(
# # # #         frame,
# # # #         conf=CONF,
# # # #         iou=IOU,
# # # #         persist=True,
# # # #         tracker="bytetrack.yaml"
# # # #     )

# # # #     for r in results:
# # # #         if r.boxes is None or r.boxes.id is None:
# # # #             continue

# # # #         for box, track_id in zip(r.boxes.xyxy, r.boxes.id):
# # # #             x1, y1, x2, y2 = map(int, box)
# # # #             tid = int(track_id)

# # # #             cx = int((x1 + x2) / 2)
# # # #             cy = int((y1 + y2) / 2)

# # # #             # -------------------------------
# # # #             # CHECK IF INSIDE ROI
# # # #             # -------------------------------
# # # #             inside = cv2.pointPolygonTest(roi_pts, (cx, cy), False)
# # # #             if inside < 0:
# # # #                 continue

# # # #             # -------------------------------
# # # #             # PERSPECTIVE TRANSFORM POINT
# # # #             # -------------------------------
# # # #             pt = np.array([[[cx, cy]]], dtype=np.float32)
# # # #             warped_pt = cv2.perspectiveTransform(pt, M)[0][0]

# # # #             now = time.time()

# # # #             speed_kmh = 0

# # # #             if tid in prev_positions:
# # # #                 dx = warped_pt[0] - prev_positions[tid][0]
# # # #                 dy = warped_pt[1] - prev_positions[tid][1]

# # # #                 pixel_dist = np.sqrt(dx * dx + dy * dy)
# # # #                 meter_dist = pixel_dist * meters_per_pixel

# # # #                 speed_mps = meter_dist * fps
# # # #                 speed_kmh = speed_mps * 3.6

# # # #             prev_positions[tid] = warped_pt
# # # #             prev_times[tid] = now

# # # #             # -------------------------------
# # # #             # DRAW BOX & INFO
# # # #             # -------------------------------
# # # #             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
# # # #             cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

# # # #             cv2.putText(
# # # #                 frame,
# # # #                 f"ID {tid} | {speed_kmh:.1f} km/h",
# # # #                 (x1, y1 - 10),
# # # #                 cv2.FONT_HERSHEY_SIMPLEX,
# # # #                 0.6,
# # # #                 (255, 255, 255),
# # # #                 2
# # # #             )

# # # #     preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
# # # #     cv2.imshow("YOLO Track", preview)

# # # #     if cv2.waitKey(1) & 0xFF == 27:
# # # #         break

# # # # cap.release()
# # # # cv2.destroyAllWindows()
















# # # import cv2
# # # import numpy as np
# # # import time
# # # from ultralytics import YOLO

# # # # ===============================
# # # # CONFIG
# # # # ===============================
# # # MODEL_PATH = "best.pt"        # or yolov8n.pt
# # # VIDEO_PATH = "plant_vid_1.mp4"

# # # PREVIEW_W, PREVIEW_H = 1280, 720
# # # CONF = 0.4
# # # IOU = 0.5

# # # # ---- REAL WORLD SIZE (meters) ----
# # # ROI_LENGTH_M = 80   # road length
# # # ROI_WIDTH_M  = 8    # road width

# # # # ===============================
# # # # ROI POINTS (YOUR INPUT)
# # # # ===============================
# # # roi_pts = np.array([
# # #     [826, 327],
# # #     [951, 318],
# # #     [1452, 912],
# # #     [1111, 949]
# # # ], dtype=np.float32)

# # # # ===============================
# # # # LOAD MODEL
# # # # ===============================
# # # model = YOLO(MODEL_PATH)

# # # cap = cv2.VideoCapture(VIDEO_PATH)

# # # fps = cap.get(cv2.CAP_PROP_FPS)
# # # print(f"[INFO] Video FPS: {fps:.2f}")

# # # # ===============================
# # # # PERSPECTIVE TRANSFORM
# # # # ===============================
# # # dst_width_px  = 800   # represents 80 meters
# # # dst_height_px = 80    # represents 8 meters

# # # dst_pts = np.array([
# # #     [0, 0],
# # #     [dst_width_px, 0],
# # #     [dst_width_px, dst_height_px],
# # #     [0, dst_height_px]
# # # ], dtype=np.float32)

# # # M = cv2.getPerspectiveTransform(roi_pts, dst_pts)

# # # # ===============================
# # # # METERS PER PIXEL
# # # # ===============================
# # # meters_per_pixel = ROI_LENGTH_M / dst_width_px

# # # """
# # # Meter-per-pixel calculation:
# # # ROI real length = 80 meters
# # # Warped ROI pixel width = 800 pixels

# # # meters_per_pixel = 80 / 800 = 0.1 meters per pixel
# # # """

# # # print(f"[INFO] Meters per pixel: {meters_per_pixel:.4f}")

# # # # ===============================
# # # # TRACK STORAGE
# # # # ===============================
# # # prev_positions = {}
# # # prev_speed = {}

# # # # ===============================
# # # # WINDOW
# # # # ===============================
# # # cv2.namedWindow("YOLO Track", cv2.WINDOW_NORMAL)
# # # cv2.resizeWindow("YOLO Track", PREVIEW_W, PREVIEW_H)

# # # # ===============================
# # # # MAIN LOOP
# # # # ===============================
# # # while True:
# # #     ret, frame = cap.read()
# # #     if not ret:
# # #         break

# # #     # Draw ROI (yellow)
# # #     cv2.polylines(
# # #         frame,
# # #         [roi_pts.astype(int)],
# # #         True,
# # #         (0, 255, 255),
# # #         3
# # #     )

# # #     # YOLO TRACKING
# # #     results = model.track(
# # #         frame,
# # #         conf=CONF,
# # #         iou=IOU,
# # #         persist=True,
# # #         tracker="bytetrack.yaml"
# # #     )

# # #     for r in results:
# # #         if r.boxes is None or r.boxes.id is None:
# # #             continue

# # #         for box, track_id in zip(r.boxes.xyxy, r.boxes.id):
# # #             x1, y1, x2, y2 = map(int, box)
# # #             tid = int(track_id)

# # #             # ===============================
# # #             # BOTTOM-CENTER POINT (KEY FIX)
# # #             # ===============================
# # #             cx = int((x1 + x2) / 2)
# # #             cy = int(y2)

# # #             # Check if inside ROI
# # #             inside = cv2.pointPolygonTest(roi_pts, (cx, cy), False)
# # #             if inside < 0:
# # #                 continue

# # #             # Perspective transform
# # #             pt = np.array([[[cx, cy]]], dtype=np.float32)
# # #             warped_pt = cv2.perspectiveTransform(pt, M)[0][0]

# # #             speed_kmh = 0.0

# # #             if tid in prev_positions:
# # #                 dx = warped_pt[0] - prev_positions[tid][0]
# # #                 dy = warped_pt[1] - prev_positions[tid][1]

# # #                 pixel_dist = np.sqrt(dx * dx + dy * dy)
# # #                 meter_dist = pixel_dist * meters_per_pixel

# # #                 speed_mps = meter_dist * fps
# # #                 speed_kmh = speed_mps * 3.6

# # #                 # ---- Clamp unrealistic speeds ----
# # #                 if speed_kmh > 120:
# # #                     speed_kmh = 0

# # #                 # ---- Smooth speed (EMA) ----
# # #                 alpha = 0.4
# # #                 speed_kmh = alpha * speed_kmh + (1 - alpha) * prev_speed.get(tid, speed_kmh)
# # #                 prev_speed[tid] = speed_kmh

# # #             prev_positions[tid] = warped_pt

# # #             # ===============================
# # #             # DRAW
# # #             # ===============================
# # #             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
# # #             cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

# # #             cv2.putText(
# # #                 frame,
# # #                 f"ID {tid} | {speed_kmh:.1f} km/h",
# # #                 (x1, y1 - 10),
# # #                 cv2.FONT_HERSHEY_SIMPLEX,
# # #                 0.6,
# # #                 (255, 255, 255),
# # #                 2
# # #             )

# # #     preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
# # #     cv2.imshow("YOLO Track", preview)

# # #     if cv2.waitKey(1) & 0xFF == 27:
# # #         break

# # # cap.release()
# # # cv2.destroyAllWindows()





# # import cv2
# # import numpy as np
# # from ultralytics import YOLO
# # from collections import deque

# # # ===============================
# # # CONFIG
# # # ===============================
# # MODEL_PATH = "best.pt"        # your trained model
# # VIDEO_PATH = "plant_vid_1.mp4"

# # PREVIEW_W, PREVIEW_H = 1280, 720

# # CONF = 0.4
# # IOU = 0.5

# # ROI_LENGTH_M = 80   # meters
# # ROI_WIDTH_M  = 8    # meters

# # # ===============================
# # # LOAD MODEL & VIDEO
# # # ===============================
# # model = YOLO(MODEL_PATH)
# # cap = cv2.VideoCapture(VIDEO_PATH)

# # fps = cap.get(cv2.CAP_PROP_FPS)

# # # ===============================
# # # ROI POINTS (SOURCE)
# # # ===============================
# # roi_src = np.array([
# #      [826, 327],
# #      [951, 318],
# #      [1452, 912],
# #      [1111, 949]
# # ], dtype=np.float32)

# # # ===============================
# # # DESTINATION RECTANGLE (METERS)
# # # ===============================
# # roi_dst = np.array([
# #     [0, 0],
# #     [ROI_LENGTH_M, 0],
# #     [ROI_LENGTH_M, ROI_WIDTH_M],
# #     [0, ROI_WIDTH_M]
# # ], dtype=np.float32)

# # # Perspective transform
# # M = cv2.getPerspectiveTransform(roi_src, roi_dst)

# # # ===============================
# # # STORAGE
# # # ===============================
# # prev_positions = {}        # track_id -> warped position
# # speed_buffer = {}          # track_id -> deque(last 3 speeds)

# # # ===============================
# # # WINDOW
# # # ===============================
# # cv2.namedWindow("YOLO Speed", cv2.WINDOW_NORMAL)
# # cv2.resizeWindow("YOLO Speed", PREVIEW_W, PREVIEW_H)

# # # ===============================
# # # MAIN LOOP
# # # ===============================
# # while True:
# #     ret, frame = cap.read()
# #     if not ret:
# #         break

# #     results = model.track(
# #         frame,
# #         conf=CONF,
# #         iou=IOU,
# #         persist=True,
# #         tracker="bytetrack.yaml"
# #     )

# #     # Draw ROI
# #     cv2.polylines(frame, [roi_src.astype(int)], True, (0, 255, 255), 2)

# #     for r in results:
# #         if r.boxes is None or r.boxes.id is None:
# #             continue

# #         for box, tid in zip(r.boxes.xyxy, r.boxes.id):
# #             tid = int(tid)
# #             x1, y1, x2, y2 = map(int, box)

# #             # Bottom-center point
# #             cx = int((x1 + x2) / 2)
# #             cy = y2

# #             pt = np.array([[[cx, cy]]], dtype=np.float32)
# #             warped_pt = cv2.perspectiveTransform(pt, M)[0][0]

# #             wx, wy = warped_pt

# #             # Check if inside ROI (meters)
# #             if not (0 <= wx <= ROI_LENGTH_M and 0 <= wy <= ROI_WIDTH_M):
# #                 prev_positions.pop(tid, None)
# #                 continue

# #             speed_kmh = 0.0

# #             if tid in prev_positions:
# #                 dx = wx - prev_positions[tid][0]
# #                 dy = wy - prev_positions[tid][1]

# #                 meter_dist = np.sqrt(dx*dx + dy*dy)
# #                 speed_mps = meter_dist * fps
# #                 speed_kmh = speed_mps * 3.6

# #                 # Reject spikes
# #                 if speed_kmh > 120:
# #                     speed_kmh = 0

# #                 # -------- 3-value smoothing --------
# #                 if tid not in speed_buffer:
# #                     speed_buffer[tid] = deque(maxlen=3)

# #                 speed_buffer[tid].append(speed_kmh)
# #                 speed_kmh = sum(speed_buffer[tid]) / len(speed_buffer[tid])

# #             prev_positions[tid] = (wx, wy)

# #             # Draw bounding box
# #             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

# #             cv2.putText(
# #                 frame,
# #                 f"ID {tid} | {speed_kmh:.1f} km/h",
# #                 (x1, y1 - 8),
# #                 cv2.FONT_HERSHEY_SIMPLEX,
# #                 0.6,
# #                 (255, 255, 255),
# #                 2
# #             )

# #     preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
# #     cv2.imshow("YOLO Speed", preview)

# #     if cv2.waitKey(1) & 0xFF == 27:
# #         break

# # cap.release()
# # cv2.destroyAllWindows()


# import cv2
# import numpy as np
# import time
# from collections import deque
# from ultralytics import YOLO

# # =========================================================
# # CONFIG
# # =========================================================
# MODEL_PATH = "best.pt"
# VIDEO_PATH = "plant_vid_1.mp4"

# CONF = 0.4
# IOU = 0.5

# PREVIEW_W, PREVIEW_H = 1280, 720

# # ---- REAL WORLD SIZE (meters) ----
# ROI_LENGTH_M = 80    # road length
# ROI_WIDTH_M  = 8     # road width

# # =========================================================
# # ROI POINTS (clockwise)
# # =========================================================
# roi = np.array([
#     [826, 327],
#     [951, 318],
#     [1452, 912],
#     [1111, 949]
# ], dtype=np.float32)

# # =========================================================
# # LOAD MODEL
# # =========================================================
# model = YOLO(MODEL_PATH)
# cap = cv2.VideoCapture(VIDEO_PATH)

# fps = cap.get(cv2.CAP_PROP_FPS)
# print(f"[INFO] FPS: {fps:.2f}")

# # =========================================================
# # PERSPECTIVE TRANSFORM
# # =========================================================
# DST_W = 800   # pixels → represents 80 meters
# DST_H = 80    # pixels → represents 8 meters

# dst_pts = np.array([
#     [0, 0],
#     [DST_W, 0],
#     [DST_W, DST_H],
#     [0, DST_H]
# ], dtype=np.float32)

# warp_matrix = cv2.getPerspectiveTransform(roi, dst_pts)

# # =========================================================
# # METERS PER PIXEL
# # =========================================================
# meters_per_pixel = ROI_LENGTH_M / DST_W

# """
# Meter-per-pixel calculation:
# Real road length = 80 meters
# Warped width     = 800 pixels

# meters_per_pixel = 80 / 800 = 0.1 m/pixel
# """
# print(f"[INFO] meters_per_pixel = {meters_per_pixel:.4f}")

# # =========================================================
# # TRACK STORAGE
# # =========================================================
# prev_position = {}          # track_id → last warped point
# speed_buffer = {}           # track_id → deque(last 3 speeds)

# # =========================================================
# # WINDOW
# # =========================================================
# cv2.namedWindow("Video", cv2.WINDOW_NORMAL)
# cv2.resizeWindow("Video", PREVIEW_W, PREVIEW_H)

# # =========================================================
# # MAIN LOOP
# # =========================================================
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # Draw ROI
#     cv2.polylines(frame, [roi.astype(int)], True, (0, 255, 255), 3)

#     results = model.track(
#         frame,
#         persist=True,
#         conf=CONF,
#         iou=IOU,
#         tracker="bytetrack.yaml"
#     )

#     for r in results:
#         if r.boxes is None or r.boxes.id is None:
#             continue

#         for box, tid in zip(r.boxes.xyxy, r.boxes.id):
#             x1, y1, x2, y2 = map(int, box)
#             tid = int(tid)

#             # ---------------------------------
#             # Bottom-center point (IMPORTANT)
#             # ---------------------------------
#             cx = int((x1 + x2) / 2)
#             cy = int(y2)

#             # Check inside ROI
#             if cv2.pointPolygonTest(roi, (cx, cy), False) < 0:
#                 continue

#             # Perspective transform
#             pt = np.array([[[cx, cy]]], dtype=np.float32)
#             warped_pt = cv2.perspectiveTransform(pt, warp_matrix)[0][0]

#             speed_kmh = 0.0

#             if tid in prev_position:
#                 dx = warped_pt[0] - prev_position[tid][0]
#                 dy = warped_pt[1] - prev_position[tid][1]

#                 pixel_dist = np.sqrt(dx * dx + dy * dy)
#                 meter_dist = pixel_dist * meters_per_pixel

#                 speed_mps = meter_dist * fps
#                 speed_kmh = speed_mps * 3.6

#                 # Reject garbage spikes
#                 if speed_kmh > 120:
#                     speed_kmh = 0

#                 # ---------------------------------
#                 # SPEED SMOOTHING (LAST 3 VALUES)
#                 # ---------------------------------
#                 if tid not in speed_buffer:
#                     speed_buffer[tid] = deque(maxlen=3)

#                 speed_buffer[tid].append(speed_kmh)
#                 speed_kmh = sum(speed_buffer[tid]) / len(speed_buffer[tid])

#             prev_position[tid] = warped_pt

#             # ---------------------------------
#             # DRAW
#             # ---------------------------------
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

#             cv2.putText(
#                 frame,
#                 f"ID {tid} | {speed_kmh:.1f} km/h",
#                 (x1, y1 - 10),
#                 cv2.FONT_HERSHEY_SIMPLEX,
#                 0.6,
#                 (255, 255, 255),
#                 2
#             )

#     preview = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
#     cv2.imshow("Video", preview)

#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()








import cv2
import numpy as np
from ultralytics import YOLO
from collections import deque

# =========================================================
# CONFIG
# =========================================================
MODEL_PATH = "best1.pt"
#VIDEO_PATH = "plant_vid_1.mp4"
VIDEO_PATH = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"
CONF = 0.4
IOU = 0.5

PREVIEW_W, PREVIEW_H = 1280, 720

# ---- REAL WORLD SIZE (meters) ----
ROI_LENGTH_M = 80
ROI_WIDTH_M  = 8

# =========================================================
# ROI POINTS (clockwise)
# =========================================================
roi = np.array([
    [826, 327],
    [951, 318],
    [1452, 912],
    [1111, 949]
], dtype=np.float32)

# =========================================================
# SPEED RAMP FUNCTION (KEY LOGIC)
# =========================================================
def ramp_speed(prev, target, step=1.0):
    if prev < target:
        return min(prev + step, target)
    elif prev > target:
        return max(prev - step, target)
    return prev

# =========================================================
# LOAD MODEL & VIDEO
# =========================================================
model = YOLO(MODEL_PATH)
cap = cv2.VideoCapture(VIDEO_PATH)

fps = cap.get(cv2.CAP_PROP_FPS)
print(f"[INFO] FPS: {fps:.2f}")

# =========================================================
# PERSPECTIVE TRANSFORM
# =========================================================
DST_W = 800   # px → 80 meters
DST_H = 80    # px → 8 meters

dst_pts = np.array([
    [0, 0],
    [DST_W, 0],
    [DST_W, DST_H],
    [0, DST_H]
], dtype=np.float32)

warp_matrix = cv2.getPerspectiveTransform(roi, dst_pts)

# =========================================================
# METERS PER PIXEL
# =========================================================
meters_per_pixel = ROI_LENGTH_M / DST_W
print(f"[INFO] meters_per_pixel = {meters_per_pixel:.4f}")

# =========================================================
# TRACK STORAGE
# =========================================================
prev_position = {}        # track_id → last warped point
speed_buffer = {}         # track_id → deque(last 3 speeds)
display_speed = {}        # track_id → shown speed

# =========================================================
# WINDOW
# =========================================================
cv2.namedWindow("Video", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Video", PREVIEW_W, PREVIEW_H)

# =========================================================
# MAIN LOOP
# =========================================================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Draw ROI
    cv2.polylines(frame, [roi.astype(int)], True, (0, 255, 255), 3)

    results = model.track(
        frame,
        persist=True,
        conf=CONF,
        iou=IOU,
        tracker="bytetrack.yaml"
    )

    for r in results:
        if r.boxes is None or r.boxes.id is None:
            continue

        for box, tid in zip(r.boxes.xyxy, r.boxes.id):
            x1, y1, x2, y2 = map(int, box)
            tid = int(tid)

            # -------------------------------
            # Bottom-center point
            # -------------------------------
            cx = int((x1 + x2) / 2)
            cy = int(y2)

            # Check inside ROI
            if cv2.pointPolygonTest(roi, (cx, cy), False) < 0:
                continue

            # Perspective transform
            pt = np.array([[[cx, cy]]], dtype=np.float32)
            warped_pt = cv2.perspectiveTransform(pt, warp_matrix)[0][0]

            measured_speed = 0.0

            if tid in prev_position:
                dx = warped_pt[0] - prev_position[tid][0]
                dy = warped_pt[1] - prev_position[tid][1]

                pixel_dist = np.sqrt(dx * dx + dy * dy)
                meter_dist = pixel_dist * meters_per_pixel

                speed_mps = meter_dist * fps
                measured_speed = speed_mps * 3.6

                # Reject unrealistic spikes
                if measured_speed > 120:
                    measured_speed = 0.0

                # -------- smooth raw measurement (3 values) --------
                if tid not in speed_buffer:
                    speed_buffer[tid] = deque(maxlen=3)

                speed_buffer[tid].append(measured_speed)
                measured_speed = sum(speed_buffer[tid]) / len(speed_buffer[tid])

            prev_position[tid] = warped_pt

            # -------- SPEED RAMPING (NO JUMPS) --------
            if tid not in display_speed:
                display_speed[tid] = measured_speed

            display_speed[tid] = ramp_speed(
                display_speed[tid],
                measured_speed,
                step=1.0   # km/h per frame (change to 0.5 if needed)
            )

            final_speed = display_speed[tid]

            # -------------------------------
            # DRAW
            # -------------------------------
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
    cv2.imshow("Video", preview)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()

