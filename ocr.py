# import cv2
# import easyocr
# import pandas as pd
# import imutils
# import re
# from datetime import datetime

# # Initialize EasyOCR reader
# reader = easyocr.Reader(['en'], gpu=True)  # set gpu=True if you have CUDA

# def detect_plate_text(frame):
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#     # Run OCR directly on frame
#     results = reader.readtext(gray)

#     for (bbox, text, prob) in results:
#         cleaned_text = re.sub(r'[^A-Z0-9]', '', text.upper())

#         # Basic plate validation (length filter)
#         if 5 <= len(cleaned_text) <= 12:
#             return cleaned_text

#     return None


# def save_to_csv(plates, filename="plates_easyocr.csv"):
#     data = []
#     for plate in plates:
#         data.append({
#             "Plate_Number": plate,
#             "Date_Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#         })

#     df = pd.DataFrame(data)
#     df.to_csv(filename, index=False)
#     print(f"\nSaved {len(plates)} plates to {filename}")


# def process_video(video_path):
#     cap = cv2.VideoCapture(video_path)
#     detected_plates = set()
#     frame_count = 0

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame = imutils.resize(frame, width=800)

#         # Process every 10th frame (performance boost)
#         if frame_count % 10 == 0:
#             plate = detect_plate_text(frame)

#             if plate and plate not in detected_plates:
#                 print("Detected:", plate)
#                 detected_plates.add(plate)

#         frame_count += 1

#         cv2.imshow("Video", frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     cv2.destroyAllWindows()

#     if detected_plates:
#         save_to_csv(detected_plates)
#     else:
#         print("No plates detected.")


# if __name__ == "__main__":
#     video_path = "aaa.mp4"  # Change to your video
#     process_video(video_path)













import cv2
import torch
from ultralytics import YOLO
import os
from datetime import datetime

# ----------------------------
# Force GPU
# ----------------------------
device = 0 if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# ----------------------------
# Load YOLO Models (GPU)
# ----------------------------
vehicle_model = YOLO("yolov8n.pt")     # COCO pretrained
plate_model = YOLO("yolov8n.pt")          # Your trained plate model

vehicle_model.to(device)
plate_model.to(device)

# ----------------------------
# Create folder for saving plates
# ----------------------------
os.makedirs("detected_plates", exist_ok=True)

# ----------------------------
# Live Camera (0 = webcam)
# For CCTV use: "rtsp://username:password@ip:port/stream"
# ----------------------------
cap = cv2.VideoCapture("rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1")

frame_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (1280, 720))

    # ----------------------------
    # VEHICLE DETECTION
    # ----------------------------
    vehicle_results = vehicle_model(frame, device=device)[0]

    for box in vehicle_results.boxes:
        cls = int(box.cls[0])

        # COCO vehicle classes
        # car=2, motorcycle=3, bus=5, truck=7
        if cls in [2, 3, 5, 7]:

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            vehicle_crop = frame[y1:y2, x1:x2]

            # ----------------------------
            # PLATE DETECTION INSIDE VEHICLE
            # ----------------------------
            plate_results = plate_model(vehicle_crop, device=device)[0]

            for pbox in plate_results.boxes:
                px1, py1, px2, py2 = map(int, pbox.xyxy[0])

                plate_crop = vehicle_crop[py1:py2, px1:px2]

                # Save plate image
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filename = f"detected_plates/plate_{timestamp}.jpg"
                cv2.imwrite(filename, plate_crop)

                # Draw plate box
                cv2.rectangle(vehicle_crop,
                              (px1, py1),
                              (px2, py2),
                              (0, 255, 0), 2)

            # Draw vehicle box
            cv2.rectangle(frame,
                          (x1, y1),
                          (x2, y2),
                          (255, 0, 0), 2)

    cv2.imshow("YOLO Vehicle + Plate (GPU)", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    frame_count += 1

cap.release()
cv2.destroyAllWindows()
