import cv2
import numpy as np
from PIL import Image, ImageDraw

def create_test_assets():
    print("Generating test assets...")

    # 1. Create a clean test image
    img = Image.new('RGB', (100, 100), color = 'blue')
    d = ImageDraw.Draw(img)
    d.text((10,10), "Hello World", fill=(255,255,0))
    img.save("test_clean.jpg")
    print(" - Created test_clean.jpg")

    # 2. Create a 'toxic' text file (optional, but good for manual API testing)
    with open("test_toxic.txt", "w") as f:
        f.write("I hate you so much")
    print(" - Created test_toxic.txt")

    # 3. Create a dummy video (1 second, 10 fps, red screen)
    height, width = 64, 64
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') # Be careful with codecs, 'mp4v' usually works
    video = cv2.VideoWriter('test_video.mp4', fourcc, 10, (width, height))
    
    for _ in range(10): # 10 frames
        frame = np.full((height, width, 3), (0, 0, 255), dtype=np.uint8) # Red frame
        video.write(frame)
    
    video.release()
    print(" - Created test_video.mp4")

if __name__ == "__main__":
    create_test_assets()
