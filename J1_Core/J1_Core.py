from WakeWordEngine import WakeWordDetector
from Voice import RealAISpeechEngine
import IntentEngine
import Executor
from plyer import notification
import threading
import pyodbc
import json
from datetime import datetime

class RealAIAssistant:

    def __init__(self):
        self.voice_engine = RealAISpeechEngine()
        self.voice_engine.initialize()
        self.user = 'Mr.Sanjay'
        self.version = 'Core_J1'
        # processing control
        self.is_processing = False
        self.lock = threading.Lock()

        # wakeword detector
        self.wake_detector = WakeWordDetector(
            callback=self.on_command
        )
        with open('config.json', "r") as f:
            self.config = json.load(f)

        self.db_conn = None
        self.cursor = None
        self.is_sql_connected = False
        res = self.database_connection()
        IntentEngine.database_connection()
        self.voice_engine.speak(f"Sir, Jarvis System Ready and Operational and {res['message']}")

    def log_result(self ,text ,  llm_output , response):

        return_type = llm_output.get("return_type", "unknown")
        llm_time = llm_output.get("latency", None)
        intent_data = llm_output.get("intent", [])
        intent = json.dumps(intent_data)
        if self.is_sql_connected:
            try:
                self.cursor.execute("""
                    INSERT INTO AssistantLogs
                    (timestamp, user_text, intent, llm_time, response, return_type, remarks, [user], assistant_version, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    datetime.now(),
                    text,
                    str(intent),
                    llm_time,
                    json.dumps(response),
                    return_type,
                    '',
                    self.user,
                    self.version,
                    '1'
                ))

                self.db_conn.commit()

            except Exception as e:
                print("DB Error:", e)
        pass

    def database_connection(self):

        try:

            db_config = self.config["database"]

            driver = db_config["driver"]
            server = db_config["server"]
            database = db_config["database"]
            trusted = db_config["trusted_connection"]

            conn_string = (
                f"Driver={{{driver}}};"
                f"Server={server};"
                f"Database={database};"
                f"Trusted_Connection={'yes' if trusted else 'no'};"
            )

            self.db_conn = pyodbc.connect(conn_string)
            self.cursor = self.db_conn.cursor()

            self.is_sql_connected = True

            return {
                "status": True,
                "message": "Connected to SQL Server successfully"
            }

        except Exception as e:

            self.is_sql_connected = False

            return {
                "status": False,
                "message": f"Database connection failed: {str(e)}"
            }


        except Exception as e:
            print("DB Connection Error:", e)
            self.is_sql_connected = False
            return {
                "status": True ,
                "Message": f"Connected to SQL Server failed with error: {e}"
            }


    # -----------------------------------------
    def on_command(self, text , source = 'voice'):

        # prevent multiple commands running together
        with self.lock:
            if self.is_processing:
                print("⚠ Already processing command, ignoring:", text)
                return
            self.is_processing = True

        try:
            print("📥 Command Received:", text)

            if not self.voice_engine.is_ready():
                print("⚠ Voice engine not ready")
                return

            result = IntentEngine.extract_intent(
                text,
                True,
                True,
                True
            )

            f_res = Executor.execute_intents(result)
            self.log_result(text , result , f_res)
            if source == 'voice': self.voice_engine.speak(f_res["message"])

            return f_res

        except Exception as e:
            print("❌ Error:", e)

        finally:
            # release processing flag
            with self.lock:
                self.is_processing = False

    # -----------------------------------------
    def start(self):

        print("🎧 Starting Wakeword Listener...")

        # wakeword in background thread
        self.wake_thread = threading.Thread(
            target=self.wake_detector.start,
            daemon=True
        )

        self.wake_thread.start()

    # -----------------------------------------
    def stop(self):
        self.wake_detector.stop()
        print("🛑 Assistant Stopped")


# -------------------------------------------------
if __name__ == "__main__":

    assistant = RealAIAssistant()
    assistant.start()

    # manual command also works
    while True:
       x =  input("")
       assistant.on_command(x , 'text')