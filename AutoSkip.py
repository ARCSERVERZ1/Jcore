import pyautogui
import time

IMAGE_PATH = "test.png"
CONFIDENCE = 0.3

print("🔍 Watching for Youtube Skip Button... Press CTRL+C to stop")

while True:
    try:

        location = pyautogui.locateCenterOnScreen(
            IMAGE_PATH,
            confidence=CONFIDENCE
        )

        if location:
            print(f"✅ Found at {location}")
            pyautogui.click(location)
            time.sleep(1)

    except pyautogui.ImageNotFoundException:
        # Image not found — this is normal
        pass

    except KeyboardInterrupt:
        print("\n🛑 Stopped by user")
        break

    time.sleep(0.5)