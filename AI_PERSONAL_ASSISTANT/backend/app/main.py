from fastapi import FastAPI
from pydantic import BaseModel

from app.core.router import route_request

app = FastAPI()

class ChatRequest(BaseModel):
    user_input: str


@app.get("/")
def home():
    return {"status": "AI Assistant Running"}


@app.post("/chat")
def chat(request: ChatRequest):
    response = route_request(request.user_input)
    return {"response": response}