import os
import cv2
import numpy as np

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

# =========================================================
# CONFIG
# =========================================================
RTSP_URL = "rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"

PREVIEW_W = 1280
PREVIEW_H = 720

# =========================================================
points = []
frame_w = 1
frame_h = 1

# =========================================================
def mouse_callback(event, x, y, flags, param):
    global points, frame_w, frame_h

    # Convert preview → original frame coords
    real_x = int(x * frame_w / PREVIEW_W)
    real_y = int(y * frame_h / PREVIEW_H)

    if event == cv2.EVENT_LBUTTONDOWN:
        points.append([real_x, real_y])
        print(f"Point Added (Real): [{real_x}, {real_y}]")

    if event == cv2.EVENT_RBUTTONDOWN:
        if len(points) > 0:
            removed = points.pop()
            print(f"Removed: {removed}")

# =========================================================
cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

cv2.namedWindow("Point Picker", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Point Picker", PREVIEW_W, PREVIEW_H)
cv2.setMouseCallback("Point Picker", mouse_callback)

print("\n=== CONTROLS ===")
print("Left Click  → Add Point")
print("Right Click → Remove Last Point")
print("C → Clear All Points")
print("S → Print Points")
print("ESC → Exit")
print("=================\n")

# =========================================================
while True:

    for _ in range(2):
        cap.grab()

    ret, frame = cap.read()
    if not ret:
        continue

    frame_h, frame_w = frame.shape[:2]

    display = frame.copy()

    # Draw points (convert real → preview for drawing)
    for p in points:
        draw_x = int(p[0] * PREVIEW_W / frame_w)
        draw_y = int(p[1] * PREVIEW_H / frame_h)
        cv2.circle(display, (draw_x, draw_y), 5, (0,0,255), -1)

    if len(points) >= 2:
        draw_pts = []
        for p in points:
            dx = int(p[0] * PREVIEW_W / frame_w)
            dy = int(p[1] * PREVIEW_H / frame_h)
            draw_pts.append([dx, dy])

        cv2.polylines(display,[np.array(draw_pts)],False,(255,0,0),2)

    if len(points) >= 3:
        draw_pts = []
        for p in points:
            dx = int(p[0] * PREVIEW_W / frame_w)
            dy = int(p[1] * PREVIEW_H / frame_h)
            draw_pts.append([dx, dy])

        cv2.polylines(display,[np.array(draw_pts)],True,(0,255,0),2)

    preview = cv2.resize(display,(PREVIEW_W,PREVIEW_H))
    cv2.imshow("Point Picker", preview)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('c'):
        points.clear()
        print("Points Cleared")

    if key == ord('s'):
        print("\nROI_POINTS = [")
        for p in points:
            print(f"    {p},")
        print("]\n")

    if key == 27:
        break

cap.release()
cv2.destroyAllWindows()
