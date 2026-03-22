import ollama
import json
import time
from pathlib import Path
from json_repair import repair_json
import inspect
import Actions
import Executor
import pyodbc
# ==============================
# CONFIG
# ==============================

MODEL_NAME = "qwen2.5:1.5b-instruct"
PROMPT_FILE = "PromptTemplate.txt"

MAX_RETRIES = 2
KEEP_ALIVE = "10m"
CONFIG =None
CONFIG_PATH = 'config.json'
with open(CONFIG_PATH, "r") as f:
    CONFIG = json.load(f)

db_conn = None
cursor = None

def database_connection():
    global db_conn, cursor

    try:
        db_config = CONFIG["database"]

        conn_string = (
            f"Driver={{{db_config['driver']}}};"
            f"Server={db_config['server']};"
            f"Database={db_config['database']};"
            f"Trusted_Connection={'yes' if db_config['trusted_connection'] else 'no'};"
        )

        db_conn = pyodbc.connect(conn_string)
        cursor = db_conn.cursor()

        print("✅ Connected to SQL Server")

    except Exception as e:
        print("❌ DB Connection Error:", e)

# ==============================
# CORE COMMANDS (NO LLM NEEDED)
# ==============================

CORE_COMMANDS = {
    "refresh prompt": {
        "function": "refresh_prompt",
        "argument": "",
        "message": "Prompt template refreshed"
    }
}


# ==============================
# WARMUP MODEL
# ==============================

def warmup():

    print("🔥 Warming up model...")

    try:
        ollama.chat(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": "warmup"}],
            keep_alive=KEEP_ALIVE
        )

        print("✅ Model ready")

    except Exception as e:
        print("Warmup failed:", e)


# ==============================
# CACHE RETRIEVAL (PLACEHOLDER)
# ==============================

def cache_retrieval(user_text):
    global cursor
    try:
        print(user_text)
        cursor.execute("""
            SELECT TOP 1 intent
            FROM AssistantLogs
            WHERE user_text = ?
            AND status = 1
            ORDER BY timestamp DESC
        """, (user_text,))

        row = cursor.fetchone()

        if row:
            print("⚡ Cache Hit")
            print(json.loads(row[0]))
            return json.loads(row[0])

        return None

    except Exception as e:
        print("Cache retrieval error:", e)
        return None

def build_prompt():

    base_prompt = Path(PROMPT_FILE).read_text()

    tools = load_tools()

    tool_block = "\n\nAvailable Functions:\n"

    for tool in tools:

        tool_block += f"\nFunction: {tool['function']}\n"

        if tool["description"]:
            tool_block += f"Description: {tool['description']}\n"

        tool_block += "Arguments:\n"

        for arg in tool["arguments"]:
            tool_block += f" - {arg}\n"

    return base_prompt + tool_block

def load_tools():

    tools = []

    for name, func in inspect.getmembers(Actions, inspect.isfunction):

        signature = inspect.signature(func)

        args = []

        for param in signature.parameters.values():
            args.append(param.name)

        tools.append({
            "function": name,
            "description": inspect.getdoc(func) or "",
            "arguments": args
        })

    return tools
# ==============================
# CORE COMMAND ROUTER
# ==============================

def check_core_command(user_text):

    text = user_text.lower().strip()

    for cmd in CORE_COMMANDS:
        if cmd == text:
            return CORE_COMMANDS[cmd]

    return None


# ==============================
# JSON EXTRACTION
# ==============================

def extract_json(text):

    start = text.find("[")
    end = text.rfind("]")

    if start == -1 or end == -1:
        print("⚠ No JSON array detected")
        return None

    json_str = text[start:end+1]

    try:
        # 🔧 Repair invalid JSON from LLM
        repaired = repair_json(json_str)

        print("\n🔧 Repaired JSON:")
        print(repaired)

        return json.loads(repaired)

    except Exception as e:

        print("❌ JSON repair failed:", e)
        print("Raw JSON:", json_str)

        return None


# ==============================
# CALL LLM
# ==============================
SYSTEM_PROMPT = build_prompt()
print(SYSTEM_PROMPT)
def call_llm(user_text):

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text}
    ]

    for attempt in range(MAX_RETRIES):

        try:

            start = time.time()

            response = ollama.chat(
                model=MODEL_NAME,
                messages=messages,
                keep_alive=KEEP_ALIVE,
                # options={
                #     "temperature": 0,
                #     "num_predict": 120
                # }
                options={
                    "temperature": 0,
                    "num_predict": 300,
                    "top_k": 20,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "stop": ["\n\n"]
                }



            )

            latency = round(time.time() - start, 4)

            text = response["message"]["content"].strip()
            #
            print("*"*15)
            print(f"LLM Output : {text}")
            print("*" * 15)

            return text, latency

        except Exception as e:
            print(f"LLM error attempt {attempt+1}:", e)

    return "", 0


# ==============================
# PARSE INTENT
# ==============================

def parse_intent(raw_text):

    data = extract_json(raw_text)

    if data is None:
        return [{
            "function": "unknown",
            "arguments": {},
            "message": "",
            "assistant_note": raw_text
        }]

    results = []

    for obj in data:

        function = obj.get("function", "unknown")
        arguments = obj.get("arguments", {})   # <-- FIX HERE
        message = obj.get("message", "")

        results.append({
            "function": function,
            "arguments": arguments,
            "message": message
        })

    return results


# ==============================
# MAIN INTENT ENGINE
# ==============================

def extract_intent(user_text, use_cache=True, use_core=True , show_llm_output = False):

    start_time = time.time()
    # if command.find("type") != -1:
    #     print(f"TYPE Request {command}")
    #     match = re.search(r'type\s+(?:this\s+)?(.+)', command, re.IGNORECASE)
    #     if match:
    #         text_to_type = match.group(1).strip()
    #         time.sleep(0.1)
    #         pyautogui.write(text_to_type, interval=0.05)
    #         return
    # 1️⃣ CACHE RETRIEVAL
    if use_cache:
        cached = cache_retrieval(user_text)
        if cached:
            latency = round(time.time() - start_time, 4)
            return {
                "return_type": "cache_return",
                "latency": latency,
                "intent": cached
            }

    # 2️⃣ CORE COMMAND
    if use_core:

        core = check_core_command(user_text)

        if core:

            latency = round(time.time() - start_time, 4)

            return {
                "return_type": "core_command_return",
                "latency": latency,
                "intent": [core]
            }

    # 3️⃣ LLM FALLBACK

    raw_text, llm_latency = call_llm(user_text)

    intents = parse_intent(raw_text)

    total_latency = round(time.time() - start_time, 4)

    return {
        "return_type": "llm_return",
        "latency": total_latency,
        "intent": intents
    }


# ==============================
# MAIN LOOP
# ==============================

if __name__ == "__main__":
    warmup()
    while True:

        user = input("\nYou: ").strip()

        if not user:
            continue

        result = extract_intent(user, True, True  , True)
        Executor.execute_intents(result)

        print(json.dumps(result, indent=2))