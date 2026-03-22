import pvporcupine
import sounddevice as sd
import struct
import threading
import time
import json
import speech_recognition as sr
import numpy as np
from plyer import notification
import chime


class WakeWordDetector:

    def __init__(self, config_path="config.json", callback=None):
        """
        callback(text) -> function that receives recognized speech
        """
        self.callback = callback
        self.running = False
        self.engine = None
        self.last_trigger_time = 0

        with open(config_path, "r") as f:
            self.config = json.load(f)

        self._initialize_engine()

    # --------------------------------------------------
    def _initialize_engine(self):
        try:
            self.engine = pvporcupine.create(
                access_key=self.config["wakeword"]["porcupine_access_key"],
                keyword_paths=[self.config["wakeword"]["wakeword_path"]]
            )
            print("✅ Wakeword engine initialized")
        except Exception as e:
            print("❌ Wakeword Init Error:", e)

    # --------------------------------------------------
    def _play_beep(self):
        """Generate tiny beep sound (no external file needed)"""
        frequency = 1000  # Hz
        duration = 0.2    # seconds
        sample_rate = 44100

        t = np.linspace(0, duration, int(sample_rate * duration), False)
        tone = np.sin(frequency * t * 2 * np.pi)
        audio = tone * (2**15 - 1) / np.max(np.abs(tone))
        audio = audio.astype(np.int16)

    def show_notification(self, title, message, duration=3):
        notification.notify(
            title=title,
            message=message,
            timeout=duration
        )

    # --------------------------------------------------
    def _listen_command(self):
        recognizer = sr.Recognizer()
        mic = sr.Microphone()

        print("🎤 Listening for command...")

        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(
                source,
                phrase_time_limit=self.config.get("PHRASE_TIME_LIMIT", 8)
            )

        try:
            text = recognizer.recognize_google(
                audio,
                language=self.config.get("LANGUAGE", "en-IN")
            )
            print("🗣 You said:", text)
            return text

        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None

        except sr.RequestError as e:
            print("❌ Google API error:", e)
            return None

    # --------------------------------------------------
    def _handle_wake(self):
        print("🔥 Wakeword Detected")
        chime.success()

        self._play_beep()          # 1️⃣ Play tiny sound
        text = self._listen_command()  # 2️⃣ Start speech recognition

        if text and self.callback:
            self.callback(text)    # 3️⃣ Return result

    # --------------------------------------------------
    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(status)

        pcm = struct.unpack_from("h" * frames, indata)
        result = self.engine.process(pcm)

        if result >= 0:
            now = time.time()
            cooldown = self.config["wakeword"].get("cooldown_seconds", 2)

            if now - self.last_trigger_time > cooldown:
                self.last_trigger_time = now
                threading.Thread(
                    target=self._handle_wake,
                    daemon=True
                ).start()

    # --------------------------------------------------
    def start(self):
        if not self.engine:
            print("Wakeword engine not initialized.")
            return

        self.running = True
        print("🟢 Listening for wakeword...")

        with sd.InputStream(
                channels=1,
                samplerate=self.engine.sample_rate,
                blocksize=self.engine.frame_length,
                dtype="int16",
                callback=self._audio_callback
        ):
            while self.running:
                time.sleep(0.1)

    # --------------------------------------------------
    def stop(self):
        self.running = False
        print("🛑 Wakeword detection stopped")


# --------------------------------------------------
# Example Usage
# --------------------------------------------------

def on_command(text):
    print("📦 Returning to system:", text)
    # Here you can send text to LLM / API / Command handler


if __name__ == "__main__":
    detector = WakeWordDetector(callback=on_command)
    detector.start()