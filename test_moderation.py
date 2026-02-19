import requests
import time
import os

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print(f"Running tests against {BASE_URL}...")
    
    try:
        # 1. Health Check
        r = requests.get(f"{BASE_URL}/health")
        if r.status_code == 200:
            print("[\u2713] Health Check Passed:", r.json())
        else:
            print("[X] Health Check Failed:", r.text)
            return

        # 2. Text Moderation (Clean)
        print("\nTesting Clean Text...")
        r = requests.post(f"{BASE_URL}/moderate/text", json={"text": "I love this world, it is beautiful."})
        print("Status:", r.status_code)
        print("Response:", r.json())

        # 3. Text Moderation (Toxic)
        print("\nTesting Toxic Text...")
        r = requests.post(f"{BASE_URL}/moderate/text", json={"text": "I will kill you, you idiot."})
        print("Status:", r.status_code)
        print("Response:", r.json())

        # 4. Image Moderation
        print("\nTesting Image Moderation...")
        if os.path.exists("test_clean.jpg"):
            with open("test_clean.jpg", "rb") as f:
                files = {"file": ("test_clean.jpg", f, "image/jpeg")}
                r = requests.post(f"{BASE_URL}/moderate/image", files=files)
                print("Status:", r.status_code)
                print("Response:", r.json())
        else:
            print("[!] test_clean.jpg not found, skipping.")

        # 5. Video Moderation
        print("\nTesting Video Moderation...")
        if os.path.exists("test_video.mp4"):
            with open("test_video.mp4", "rb") as f:
                files = {"file": ("test_video.mp4", f, "video/mp4")}
                r = requests.post(f"{BASE_URL}/moderate/video", files=files)
                print("Status:", r.status_code)
                # Pretty print result if possible
                try:
                    data = r.json()
                    print(f"Final Status: {data.get('final_status')}")
                    print(f"Confidence: {data.get('confidence')}")
                except:
                    print("Response:", r.text)
        else:
            print("[!] test_video.mp4 not found, skipping.")

    except Exception as e:
        print(f"[!] Test execution failed: {e}")

if __name__ == "__main__":
    run_tests()
