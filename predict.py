from ultralytics import YOLO

model = YOLO("runs/detect/train2/weights/best.pt")

model.predict(
    source="v.jpg",   # image or video
    conf=0.4,
    save=True
)
