import os

# Folder containing images
folder_path = r"C:\Users\Vivek Derker\Desktop\spoof_cam_vehicle_detction_dataset"

# Get list of files
files = os.listdir(folder_path)

# Filter only image files (edit extensions if needed)
image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
images = [f for f in files if f.lower().endswith(image_extensions)]

# Sort images (important)
images.sort()

# Rename images
for index, image in enumerate(images, start=1):

    old_path = os.path.join(folder_path, image)

    # Keep same extension
    extension = os.path.splitext(image)[1]

    new_name = f"{index}{extension}"
    new_path = os.path.join(folder_path, new_name)

    os.rename(old_path, new_path)

print("Renaming completed.")
