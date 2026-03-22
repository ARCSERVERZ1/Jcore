from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from J1_Core import RealAIAssistant
import uvicorn

app = FastAPI()

assistant = RealAIAssistant()
assistant.start()


class ChatRequest(BaseModel):
    message: str


@app.get("/", response_class=HTMLResponse)
def home():
    with open("templates/index.html") as f:
        return f.read()


@app.post("/chat")
def chat(req: ChatRequest):
    result = assistant.on_command(req.message, "voice")

    if result:
        return {"reply": result["message"]}
    else:
        return {"reply": "No response"}


if __name__ == "__main__":
    uvicorn.run(app, host="192.168.0.114", port=8000)