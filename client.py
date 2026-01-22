import requests
import base64
import os
import mimetypes
import json
import urllib3

# Disable SSL Warnings (if used from your laptop for example)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

"""
Upscale an Image using API from www.UpscaleAPI.io

1. If image is on the Web > set image_url
   If image is on your computer > set local_image_path

2. Set your api_key

3. Execute the script
"""

# --- Configuration ---

# CHANGE URL or LOCAL PATH to the image to upscale
image_url = 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Cat_November_2010-1a.jpg/300px-Cat_November_2010-1a.jpg'
local_image_path = None # Exemple : r'C:\Portrait\10711062_n.jpg'

# CHANGE Your API Key
api_key = 'sk_live_XXX'

# URL of the API
api_url = 'https://api.upscaleapi.io/v1/upscale'


# --- Logic ---

image_input = image_url

if local_image_path:
    if not os.path.exists(local_image_path):
        print(f"Error: File not found at {local_image_path}")
        exit()

    # Récupération du type MIME et du contenu binaire
    mime_type, _ = mimetypes.guess_type(local_image_path)
    
    if not mime_type:
        print("Error: The file is not a valid image or type cannot be determined.")
        exit()

    with open(local_image_path, "rb") as image_file:
        binary_data = image_file.read()
        base64_encoded = base64.b64encode(binary_data).decode('utf-8')
        
        # Construction du Data URI
        image_input = f"data:{mime_type};base64,{base64_encoded}"

# Data payload
payload = {
    "image": image_input,       # URL or Base64 data URI
    "scale": 4,                 # Upscaling factor: 2, 4, or 8
    "face_enhance": False,      # Enable face enhancement (+1 credit)
    "format": "jpg",            # Output format: jpg, png, webp or avif
    "quality": 90               # Output quality (1-100)
}

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

print("Sending request to UpscaleAPI.io...")

try:
    # verify=False est l'équivalent de CURLOPT_SSL_VERIFYPEER = false
    response = requests.post(api_url, json=payload, headers=headers, verify=False)
    
    # Parsing JSON
    result = response.json()

    if result.get('status') == 'success':
        print("\n--- SUCCESS ---")
        print(f"Output URL: {result['data']['output_url']}")
        print(f"Credits used: {result['data']['credits_used']}")
    else:
        print("\n--- ERROR ---")
        code = result.get('code', response.status_code)
        message = result.get('message', 'Unknown error')
        print(f"Error code {code} : {message}")

except json.JSONDecodeError:
    print("Error: Failed to decode JSON response.")
    print("Raw response:", response.text)
except Exception as e:
    print(f"An unexpected error occurred: {str(e)}")