# # from onvif import ONVIFCamera
# # from zeep import Settings
# # from zeep.transports import Transport
# # from requests import Session

# # IP = "172.16.13.23"
# # PORT = 80
# # USERNAME = "vivek"
# # PASSWORD = "Vivek@007"

# # try:
# #     print("Connecting...")
# #     cam = ONVIFCamera(IP, PORT, USERNAME, PASSWORD)

# #     print("Creating device service...")
# #     device = cam.create_devicemgmt_service()

# #     print("Getting device info...")
# #     info = device.GetDeviceInformation()

# #     print("✅ SUCCESS!")
# #     print(info)

# # except Exception as e:
# #     print("❌ FAILED")
# #     print(type(e))
# #     print(e)



# from onvif import ONVIFCamera

# IP = "172.16.13.23"
# PORT = 80
# USERNAME = "vivek"
# PASSWORD = "Vivek@007"

# cam = ONVIFCamera(IP, PORT, USERNAME, PASSWORD)

# device = cam.create_devicemgmt_service()
# print("Device Info:", device.GetDeviceInformation())

# media = cam.create_media_service()
# print("Media Service Created")

# try:
#     profiles = media.GetProfiles()
#     print("Profiles:", profiles)
# except Exception as e:
#     print("Media error:", e)




from onvif import ONVIFCamera

IP = "172.16.13.23"
PORT = 80
USERNAME = "vivek"
PASSWORD = "Vivek@007"
cam = ONVIFCamera(IP, PORT, USERNAME, PASSWORD)

device = cam.create_devicemgmt_service()
info = device.GetDeviceInformation()

print("SUCCESS")
print(info)
