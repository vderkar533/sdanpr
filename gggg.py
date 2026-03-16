# import cv2
# import time
# from ultralytics import YOLO
# from onvif import ONVIFCamera

# # =========================
# # CAMERA CONFIGURATION
# # =========================

# CAMERA_IP = "172.16.13.23"
# USERNAME = "vivek"
# PASSWORD = "Vivek%40007"
# PORT = 80

# RTSP_URL = f"rtsp://vivek:Vivek%40007@172.16.13.23:554/stream1"

# # =========================
# # ZOOM SETTINGS
# # =========================

# ZOOM_IN_THRESHOLD = 150    # vehicle width small → zoom in
# ZOOM_OUT_THRESHOLD = 300   # vehicle width large → zoom out

# ZOOM_IN_SPEED = 0.5
# ZOOM_OUT_SPEED = -0.5

# ZOOM_DURATION = 0.7        # seconds
# ZOOM_COOLDOWN = 2          # seconds between zoom commands

# last_zoom_time = 0

# # =========================
# # CONNECT TO ONVIF CAMERA
# # =========================

# cam = ONVIFCamera(CAMERA_IP, PORT, USERNAME, PASSWORD)

# media = cam.create_media_service()
# ptz = cam.create_ptz_service()

# profile = media.GetProfiles()[0]
# token = profile.token


# def zoom(speed):
#     global last_zoom_time

#     current_time = time.time()

#     if current_time - last_zoom_time < ZOOM_COOLDOWN:
#         return

#     request = ptz.create_type('ContinuousMove')
#     request.ProfileToken = token
#     request.Velocity = {'Zoom': {'x': speed}}

#     ptz.ContinuousMove(request)

#     time.sleep(ZOOM_DURATION)

#     ptz.Stop({'ProfileToken': token})

#     last_zoom_time = current_time


# def zoom_in():
#     print("Zooming IN")
#     zoom(ZOOM_IN_SPEED)


# def zoom_out():
#     print("Zooming OUT")
#     zoom(ZOOM_OUT_SPEED)


# # =========================
# # LOAD YOLOv8 MODEL
# # =========================

# model = YOLO("yolov8n.pt")

# # vehicle classes in COCO
# VEHICLE_CLASSES = [2, 3, 5, 7]
# # 2=car, 3=motorcycle, 5=bus, 7=truck

# # =========================
# # OPEN CAMERA STREAM
# # =========================

# cap = cv2.VideoCapture(RTSP_URL)

# if not cap.isOpened():
#     print("Cannot connect to camera")
#     exit()

# print("System started...")

# # =========================
# # MAIN LOOP
# # =========================

# while True:

#     ret, frame = cap.read()

#     if not ret:
#         break

#     results = model(frame, verbose=False)

#     detected_vehicle = False

#     for result in results:

#         boxes = result.boxes

#         for box in boxes:

#             cls = int(box.cls[0])

#             if cls in VEHICLE_CLASSES:

#                 x1, y1, x2, y2 = map(int, box.xyxy[0])

#                 width = x2 - x1

#                 detected_vehicle = True

#                 # Draw box
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

#                 # Zoom logic
#                 if width < ZOOM_IN_THRESHOLD:
#                     zoom_in()

#                 elif width > ZOOM_OUT_THRESHOLD:
#                     zoom_out()

#                 break

#         if detected_vehicle:
#             break

#     cv2.imshow("Camera", frame)

#     if cv2.waitKey(1) == 27:
#         break


# cap.release()
# cv2.destroyAllWindows()


from onvif import ONVIFCamera

cam = ONVIFCamera('172.16.13.23', 80, 'vivek', 'Vivek@007')

media = cam.create_media_service()

profiles = media.GetProfiles()

print("ONVIF is enabled and working")