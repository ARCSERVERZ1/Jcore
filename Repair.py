from json_repair import repair_json
import json

# Simulated broken LLM output
broken_json = """
[
 {
  "function": "home_automation",
  "arguments": { "device": "light", "action": "on" },
  "message": "turn on light"
 },
 {
  "function": "youtube_automation",
  "arguments": { "query": "telugu song" },
  "message": "play telugu song in youtube"
 },
 {
  "function": "multimedia_control",
  "arguments": { "action": "forward", "seconds": 300 }
  message: "forward 5 mins"
 }
]
"""

print("===== ORIGINAL BROKEN JSON =====")
print(broken_json)

# Repair JSON
repaired = repair_json(broken_json)

print("\n===== REPAIRED JSON =====")
print(repaired)

# Convert to Python object
data = json.loads(repaired)

print("\n===== PARSED OBJECT =====")

for item in data:
    print(item)