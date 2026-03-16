from ultralytics import YOLO

# Load pretrained YOLO model
model = YOLO("yolov8n.pt")  # DO NOT train from scratch

# Train
model.train(
    data="datasetv/data.yaml",
    epochs=120,
    imgsz=640,
    batch=4,
    patience=30,
    workers=2,
    device="cpu"  # change to "0" if you have GPU
)
