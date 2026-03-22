import pyautogui
import time
import os

import os

SKIP_FOLDER = "skip"

IMAGES = []

for file in os.listdir(SKIP_FOLDER):

    if file.lower().endswith((".png", ".jpg", ".jpeg")):
        IMAGES.append(os.path.join(SKIP_FOLDER, file))

print(IMAGES)


print("🔍 Searching for image...")

location = None
while True:
    try:
        for img in IMAGES:
            location = pyautogui.locateCenterOnScreen(
                img,
                confidence=0.7
            )

            if location:
                pyautogui.moveTo(location.x, location.y)
                print("✅ Cursor moved to image position")


            time.sleep(0.5)
    except Exception as e:
        pass