# assistant_core.py

from WakeWordEngine import WakeWordDetector
from Voice import RealAISpeechEngine
import IntentEngine
import Executor
from plyer import notification

class RealAIAssistant:

    def __init__(self):

        self.voice_engine = RealAISpeechEngine()
        init_status = self.voice_engine.initialize()
        self.wake_detector = WakeWordDetector(
            callback=self.on_command)

        self.voice_engine.speak('Sir , Jarvis System Ready')

    def show_notification(self, title, message, duration=3):
        notification.notify(
            title=title,
            message=message,
            timeout=duration
        )

    def on_command(self, text):
        print("📥 Command Received:", text)
        if not self.voice_engine.is_ready():
            print("⚠ Voice engine not ready")
            return
        # result = self.voice_engine.speak(response)
        result = IntentEngine.extract_intent(text, True, True  , True)
        f_res = Executor.execute_intents(result)
        self.voice_engine.speak(f_res["message"])
    # -------------------------------------------------
    def start(self):
        print("🎧 Starting Wakeword Listener...")
        self.wake_detector.start()

    # -------------------------------------------------
    def stop(self):
        self.wake_detector.stop()
        print("🛑 Assistant Stopped")

# -------------------------------------------------
if __name__ == "__main__":
    assistant = RealAIAssistant()
    assistant.start()
    assistant.on_command('turn off light')