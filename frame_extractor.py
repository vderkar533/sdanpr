import cv2
import os

# ==========================
# CONFIG
# ==========================
video_path = "plant_vid_1.mp4"   # path to your video
output_dir = "extracted_frames"
interval_sec = 10              # extract every 5 seconds

# ==========================
# SETUP
# ==========================
os.makedirs(output_dir, exist_ok=True)

cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    raise IOError("❌ Cannot open video")

fps = cap.get(cv2.CAP_PROP_FPS)
interval_frames = int(fps * interval_sec)

print(f"FPS: {fps}")
print(f"Extracting every {interval_frames} frames")

frame_count = 0
saved_count = 0

# ==========================
# FRAME LOOP
# ==========================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    if frame_count % interval_frames == 0:
        filename = f"frame_{saved_count:05d}.jpg"
        filepath = os.path.join(output_dir, filename)
        cv2.imwrite(filepath, frame)
        print(f"Saved: {filepath}")
        saved_count += 1

    frame_count += 1

cap.release()
print("✅ Done extracting frames")
