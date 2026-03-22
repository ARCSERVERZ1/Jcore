import asyncio
import edge_tts
import tempfile
import os
from playsound import playsound


class RealAISpeechEngine:

    def __init__(self):
        self.voice = "en-US-AndrewNeural"
        self.initialized = False

    # -------------------------------------------------
    # INITIALIZE ENGINE
    # -------------------------------------------------
    def initialize(self):
        try:
            asyncio.run(self._test_connection())
            self.initialized = True
            print("✅ RealAI Speech Engine Initialized")
            return True
        except Exception as e:
            print("❌ Initialization Error:", e)
            self.initialized = False
            return str(e)

    async def _test_connection(self):
        communicate = edge_tts.Communicate("System is ready", self.voice)
        await communicate.save("temp_init.mp3")
        os.remove("temp_init.mp3")

    # -------------------------------------------------
    # CHECK STATUS
    # -------------------------------------------------
    def is_ready(self):
        return self.initialized

    # -------------------------------------------------
    # SPEAK FUNCTION (BLOCKING - FIXED)
    # -------------------------------------------------
    def speak(self, text):
        if not self.initialized:
            return "Engine not initialized"

        try:
            asyncio.run(self._generate_and_play(text))
            return True
        except Exception as e:
            print("❌ Speak Error:", e)
            return str(e)

    async def _generate_and_play(self, text):
        communicate = edge_tts.Communicate(
            text,
            self.voice,
            rate="-5%",
            pitch="-2Hz"
        )

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            temp_path = tmp.name

        await communicate.save(temp_path)

        playsound(temp_path)
        os.remove(temp_path)


# -------------------------------------------------
# FINANCIAL VOICE REPORT
# -------------------------------------------------

REPORT_TEXT = """
Sanjay, here is your quick food health summary.

Your recent meals are heavily rice based,
with frequent non vegetarian dinners.

Protein intake appears moderate,
but carbohydrate intake is high,
mainly from rice, naan, and noodles.

There are multiple fasting breakfasts,
followed by heavy lunch or dinner meals.
This pattern can cause blood sugar spikes,
slow metabolism, and fat storage.

Sodium levels are high in some meals,
especially chicken curry,
which may increase blood pressure risk over time.

Fiber intake is low in most entries,
which can affect digestion.

Compared to a balanced Indian diet,
your meals are carb heavy and protein light.

To improve:
Add more vegetables.
Increase protein in breakfast.
Reduce refined carbs at dinner.
Avoid heavy late night meals.

If this pattern continues,
risk factors include weight gain,
cholesterol increase,
and insulin resistance.

Overall status:
Needs dietary balance improvement.

End of summary.
"""


# -------------------------------------------------
# RUN
# -------------------------------------------------

if __name__ == "__main__":
    engine = RealAISpeechEngine()
    status = engine.initialize()

    if status is True:
        engine.speak(REPORT_TEXT)
    else:
        print("Engine failed:", status)