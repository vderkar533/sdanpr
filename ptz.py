# import requests
# from requests.auth import HTTPDigestAuth

# url = "http://172.16.13.23/onvif/PTZ"

# username = "vivek"
# password = "Vivek@007"

# headers = {
#     "Content-Type": "application/soap+xml; charset=utf-8"
# }

# body = """
# <s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"
#             xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl"
#             xmlns:tt="http://www.onvif.org/ver10/schema">
#   <s:Body>
#     <tptz:ContinuousMove>
#       <tptz:ProfileToken>Profile_1</tptz:ProfileToken>
#       <tptz:Velocity>
#         <tt:Zoom x="0.5"/>
#       </tptz:Velocity>
#     </tptz:ContinuousMove>
#   </s:Body>
# </s:Envelope>
# """

# response = requests.post(
#     url,
#     data=body,
#     headers=headers,
#     auth=HTTPDigestAuth(username, password)
# )

# print("Status:", response.status_code)
# print(response.text)
######ZOOM IN

# import requests
# from requests.auth import HTTPDigestAuth

# url = "http://172.16.13.23/onvif/PTZ"

# username = "vivek"
# password = "Vivek@007"

# headers = {
#     "Content-Type": "application/soap+xml; charset=utf-8"
# }

# stop_body = """
# <s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"
#             xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">
#   <s:Body>
#     <tptz:Stop>
#       <tptz:ProfileToken>Profile_1</tptz:ProfileToken>
#       <tptz:Zoom>true</tptz:Zoom>
#     </tptz:Stop>
#   </s:Body>
# </s:Envelope>
# """

# response = requests.post(
#     url,
#     data=stop_body,
#     headers=headers,
#     auth=HTTPDigestAuth(username, password)
# )

# print("Status:", response.status_code)
# print(response.text)

###########ZOOM STOP









import requests
import time
from requests.auth import HTTPDigestAuth

url = "http://172.16.13.23/onvif/PTZ"

username = "vivek"
password = "Vivek@007"

auth = HTTPDigestAuth(username, password)

headers = {
    "Content-Type": "application/soap+xml; charset=utf-8"
}

# ZOOM IN (max speed)
zoom_in = """
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"
xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl"
xmlns:tt="http://www.onvif.org/ver10/schema">
<s:Body>
<tptz:ContinuousMove>
<tptz:ProfileToken>Profile_1</tptz:ProfileToken>
<tptz:Velocity>
<tt:Zoom x="1.0"/>
</tptz:Velocity>
</tptz:ContinuousMove>
</s:Body>
</s:Envelope>
"""

# ZOOM OUT (max speed)
zoom_out = """
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"
xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl"
xmlns:tt="http://www.onvif.org/ver10/schema">
<s:Body>
<tptz:ContinuousMove>
<tptz:ProfileToken>Profile_1</tptz:ProfileToken>
<tptz:Velocity>
<tt:Zoom x="-1.0"/>
</tptz:Velocity>
</tptz:ContinuousMove>
</s:Body>
</s:Envelope>
"""

# STOP
stop = """
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope"
xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">
<s:Body>
<tptz:Stop>
<tptz:ProfileToken>Profile_1</tptz:ProfileToken>
<tptz:Zoom>true</tptz:Zoom>
</tptz:Stop>
</s:Body>
</s:Envelope>
"""

# -----------------------------
# STEP 1: ZOOM IN
# -----------------------------
print("Zooming IN...")
requests.post(url, data=zoom_in, headers=headers, auth=auth)

time.sleep(5)   # adjust depending on camera zoom speed

requests.post(url, data=stop, headers=headers, auth=auth)

# -----------------------------
# STEP 2: ZOOM OUT
# -----------------------------
print("Zooming OUT...")
requests.post(url, data=zoom_out, headers=headers, auth=auth)

time.sleep(5)

requests.post(url, data=stop, headers=headers, auth=auth)

print("Zoom cycle complete")


#########ZOOM IN AND THEN ZOOM OUT