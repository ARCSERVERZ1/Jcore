# Actions.py
from datetime import datetime
import requests
import pyautogui
import time


# import Ad_Skipper
webhooks = {
    "light_on": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=4eec9636-865b-43b6-babc-c76bea843d5f&token=35f27061-2c9e-49be-a61f-3296d5ded320&response=json",
    "light_brightness_up": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=4eec9636-865b-43b6-babc-c76bea843d5f&token=35f27061-2c9e-49be-a61f-3296d5ded320&response=json",
    "light_off": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=0b3da620-cc42-4e21-92f4-d1c84ed37639&token=084b8beb-a558-41a8-9261-fa00c3c99099&response=html",
    "light_brightness_down": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=256c3f28-ab14-4728-95dc-ac2e89bd5b4d&token=4a271866-d399-46ca-af04-495d7e756e91&response=html",

    "fan_on": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=4e77f82f-5e87-4a7e-b339-ff953c250615&token=59030153-0de3-4eba-a6fa-f50d53f4511d&response=html",
    "fan_off": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=4b487817-3de4-4507-a56d-4d45515c8a20&token=238501f9-b8ce-4c21-a107-27a7a993d869&response=html",
    "fan_speed_high": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=2cdd82c4-8299-40b8-85da-ad90ccf12f21&token=2d45c760-e3f7-46c2-9596-ffe12e503263&response=html",
    "fan_speed_low": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=eeb7a9c6-de1e-46ab-a79e-1eaf27c38425&token=aaf29ca7-4bd8-4d2e-9926-1d3f86650475&response=json",
    "fan_speed_moderate": "https://www.virtualsmarthome.xyz/url_routine_trigger/activate.php?trigger=fb347fc9-222e-430c-8f40-d7cee8a5466f&token=3697624a-aadd-40bc-bb9c-3492f6070944&response=json"
}

# Ad_Skipper.start_skip_watcher()

def trigger_webhook(key):
    if key not in webhooks:
        return {
            "Res": False,
            "message": f"No webhook mapped for {key}"
        }

    try:
        response = requests.get(webhooks[key], timeout=5)

        if response.status_code == 200:
            return {
                "Res": True,
                "message": f"setting {key.replace('_', ' ')}" ,
                "function":"home_automation"
            }

        return {
            "Res": False,
            "message": f"{key} failed with status {response.status_code}" ,

        }

    except Exception as e:
        return {
            "Res": False,
            "message": f"{key} error: {str(e)}"
        }


def home_automation(device: str, action: str, value: str = None):
    """
    Control smart home devices.

    device: fan | light | tv
    action: on | off | set_speed  | set_brightness
    value: low | medium | high
    """
    print("\n[home_automation EXECUTED]")
    print("device:", device)
    print("action:", action)
    print("value:", value)

    try:

        # Light controls
        if device == "light":

            if action == "on":
                return trigger_webhook("light_on")

            elif action == "off":
                return trigger_webhook("light_off")

            elif value == "high":
                return trigger_webhook("light_brightness_up")

            elif value == "low":
                return trigger_webhook("light_brightness_down")

        # Fan controls
        elif device == "fan":

            if action == "on":
                return trigger_webhook("fan_on")

            elif action == "off":
                return trigger_webhook("fan_off")

            elif action == "set_speed":

                if value == "high":
                    return trigger_webhook("fan_speed_high")

                elif value == "low":
                    return trigger_webhook("fan_speed_low")

                elif value == "medium":
                    return trigger_webhook("fan_speed_moderate")

        return {
            "Res": False,
            "message": "Unsupported device or action"
        }

    except Exception as e:
        return {
            "Res": False,
            "message": f"home automation error: {str(e)}"
        }

def get_current_time():
    """
       To get current time.
       """
    now = datetime.now().strftime("%I:%M %p")
    return   {
        "Res":True ,
        "message":f"Time is {now}",
        "function":"get_current_time"
    }


def multimedia_control(action: str, seconds: int = None):
    """
    Control media playback on Windows.

    action: play | pause | forward | backward | mute | unmute | full screen
    seconds: number of seconds for forward/backward
    """

    try:

        if action == "pause" or action == "play":
            pyautogui.press("space")

            return {
                "Res": True,
                "message": "Media paused" if action == "pause" else "Media playing"
            }


        elif action == "forward":

            presses = max(1, seconds // 10)

            for _ in range(presses):
                pyautogui.press("right")
                time.sleep(0.05)

            return {
                "Res": True,
                "message": f"Forwarded {seconds} seconds"
            }

        elif action == "backward":

            presses = max(1, seconds // 5)

            for _ in range(presses):
                pyautogui.press("left")
                time.sleep(0.05)

            return {
                "Res": True,
                "message": f"Rewinded {seconds} seconds"
            }
        elif action == "mute" or action == "unmute":
            pyautogui.press("volumemute")

            return {
                "Res": True,
                "message": "Media muted"
            }
        elif action == "full_screen" :
            pyautogui.press("f")

            return {
                "Res": True,
                "message": "Enter Full Screen"
            }

        else:

            return {
                "Res": False,
                "message": f"Unsupported multimedia action: {action}"
            }

    except Exception as e:

        return {
            "Res": False,
            "message": f"Multimedia control error: {str(e)}"
        }


def camera_action(camera: str):
    """
    Control camera.
    camera: open_camera_home | close_camera_home
    """
    print("\n[camera_action EXECUTED]")
    print("camera:", camera)