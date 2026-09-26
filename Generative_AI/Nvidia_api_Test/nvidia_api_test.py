import os
import requests
from dotenv import load_dotenv


# ==========================================================
# Load API Key
# ==========================================================

load_dotenv()

API_KEY = os.getenv("NVIDIA_API_KEY")

if not API_KEY:
    raise ValueError("NVIDIA_API_KEY not found in .env")


# ==========================================================
# NVIDIA Configuration
# ==========================================================

URL = "https://integrate.api.nvidia.com/v1/chat/completions"

MODEL = "z-ai/glm-5.3"


headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}


payload = {
    "model": MODEL,
    "messages": [
        {
            "role": "user",
            "content": "Reply exactly with: NVIDIA API WORKING"
        }
    ],
    "max_tokens": 100,
    "temperature": 0.5,
    "stream": False,
}


print("=" * 70)
print("NVIDIA API TEST")
print("=" * 70)

print("Model:", MODEL)
print("URL:", URL)
print("API Key Loaded:", bool(API_KEY))

print("\nSending request...\n")


try:
    response = requests.post(
        URL,
        headers=headers,
        json=payload,
        timeout=120,
    )

    print("HTTP Status:", response.status_code)

    if response.ok:
        data = response.json()

        print("\nSUCCESS ✅")

        print(
            "Response:",
            data["choices"][0]["message"]["content"]
        )

    else:
        print("\nFAILED ❌")
        print("Response:")
        print(response.text)


except requests.exceptions.Timeout:
    print("ERROR: Request timeout")


except requests.exceptions.ConnectionError:
    print("ERROR: Connection problem")


except Exception as e:
    print("ERROR:", e)