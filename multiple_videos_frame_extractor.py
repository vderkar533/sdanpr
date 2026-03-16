import cv2
import os

# ==============================
# SETTINGS
# ==============================
VIDEO_FOLDER = "multiple_videos"
OUTPUT_FOLDER = "multiple_videos_extracted_frames"
INTERVAL_SEC = 1   # extract frame every 5 seconds

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==============================
# PROCESS VIDEOS ONE BY ONE
# ==============================
for video_name in sorted(os.listdir(VIDEO_FOLDER)):
    if not video_name.lower().endswith(('.mp4', '.avi', '.mkv', '.mov')):
        continue

    video_path = os.path.join(VIDEO_FOLDER, video_name)
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"❌ Cannot open {video_name}")
        continue

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0:
        print(f"❌ FPS error in {video_name}")
        cap.release()
        continue

    duration_sec = int(total_frames / fps)
    base_name = os.path.splitext(video_name)[0]

    print(f"\n▶ Processing {video_name} ({duration_sec}s)")

    frame_idx = 0
    t = 0

    while t <= duration_sec:
        frame_idx = int(t * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)

        ret, frame = cap.read()
        if not ret:
            break

        output_name = f"{base_name}_t{t:04d}s.jpg"
        output_path = os.path.join(OUTPUT_FOLDER, output_name)

        cv2.imwrite(output_path, frame)
        print(f"  ✔ Saved {output_name}")

        t += INTERVAL_SEC

    cap.release()

print("\n🎉 All videos processed successfully!")
