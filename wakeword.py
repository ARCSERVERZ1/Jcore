import pvporcupine
import sounddevice as sd
import struct
import threading
import time
import json
from plyer import notification

class WakeWordDetector:

    def __init__(self, config_path="config.json", callback=None):
        """
        callback: function to execute when wakeword detected
        """
        self.callback = callback
        self.running = False
        self.engine = None
        self.last_trigger_time = 0

        # Load Config
        with open(config_path, "r") as f:
            self.config = json.load(f)

        self._initialize_engine()

    # --------------------------------------------------
    def show_notification(self, title, message, duration=3):
        notification.notify(
            title=title,
            message=message,
            timeout=duration
        )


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
    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(status)

        pcm = struct.unpack_from("h" * frames, indata)
        result = self.engine.process(pcm)

        if result >= 0:
            now = time.time()
            cooldown = self.config["wakeword"].get("cooldown_seconds", 2)

            # Prevent rapid retrigger
            if now - self.last_trigger_time > cooldown:
                self.last_trigger_time = now
                self.show_notification('Jarvis', 'Say Command')
                print("🔥 Wakeword Detected")

                if self.callback:
                    threading.Thread(
                        target=self.callback,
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


if __name__ == "__main__":
    detector = WakeWordDetector()
    detector.start()