import cv2
from ultralytics import YOLO

# Load your trained vehicle detection model
model = YOLO("best1.pt")

vehicle_classes = ["car", "motorcycle", "bus", "truck"]

# RTSP stream
source = "rtsp://aditya:lloyds%40123@172.16.12.240:554/stream"

cap = cv2.VideoCapture(source)

# Create resizable window and set size to 1280x720
cv2.namedWindow("Vehicle Detection - CCTV", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Vehicle Detection - CCTV", 1280, 720)

while True:
    ret, frame = cap.read()

    if not ret:
        print("Failed to grab frame")
        break

    # Run detection
    results = model(frame, conf=0.3)

    for result in results:
        boxes = result.boxes

        for box in boxes:
            cls_id = int(box.cls[0])
            class_name = model.names[cls_id]

            if class_name in vehicle_classes:

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

                label = f"{class_name} {conf:.2f}"

                cv2.putText(frame,
                            label,
                            (x1, y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0,255,0),
                            2)

    # OPTIONAL: resize frame to 1280x720 before showing (recommended)
    display_frame = cv2.resize(frame, (1280, 720))

    cv2.imshow("Vehicle Detection - CCTV", display_frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
