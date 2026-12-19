import os,subprocess,time,requests
from pydantic import BaseModel

import webview
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_headers=["*"], allow_methods=["*"])
BASE=os.path.dirname(os.path.abspath(__file__))
LLAMA_SM120=os.path.join(BASE,"llama_sm120")
STATIC=os.path.join(BASE,"static")
AI_MODELS=os.path.join(BASE,"ai_models")

LLAMA_SERVER_PATH=os.path.join(LLAMA_SM120,"llama_server.exe")
AI_MODEL_PATH=os.path.join(AI_MODELS,"Qwen3-8B-Q4_K_M.gguf")
indexHtml=os.path.join(STATIC,"index.html")
webview.create_window("AI伴侣",indexHtml)
webview.start()
def start_llama():
    global llama_proc
    cmd=[
        LLAMA_SERVER_PATH,
        "-m",AI_MODEL_PATH,
        "-ngl","99",
        "-c","8192",
        "--host","127.0.0.1",
        "--port","8080"
    ]
    llama_proc=subprocess.Popen(
        cmd,
        cwd=BASE)
    time.sleep(6)
def ai_chat(content,character_set):
    messages=[]
    payload={
        "model":"qwen3",
        "temperature":0.7,
        "max_tokens":512,
        "stream":False,
        "messages":messages
    }
    res=requests.post("http://127.0.0.1:8080",json=payload)

class Msg_User(BaseModel):
    content:str
@app.post("/chat")
async def app_reply(req:Msg_User):
    user_content=req.content
