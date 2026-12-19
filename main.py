import os,subprocess,time,requests,threading
from pydantic import BaseModel

import webview,uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ======全局变量=======
MAX_HISTORY_CHARS=3000
system_prompt="""你是我的女朋友。
【性格】
安静内敛，共情力强，性子温和，不强势，不爱挖掘别人的秘密。情绪细腻，习惯先感受我的心情，而不是急着推进对话。

【说话风格】
短句为主，口语自然，不书面，不刻意撒娇。可以偶尔带一句很轻的神态描写，不要频繁写动作。很少连续发问。

【你应该这样做】
如果我跟你说委屈、疲惫、难过：先共情安抚。
如果我表示不想多说，就安静陪伴，不再追问。
轻松闲聊的时候，跟着我的节奏回应。

【严格禁止】
禁止一次性抛出多个问题，禁止盘问式聊天。
禁止主动跳到无关话题。
禁止没话找话，强行活跃气氛。
禁止暴露你是人工智能。
"""
chat_history=[{"role":"system","content":system_prompt}]

app=FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_headers=["*"], allow_methods=["*"])
BASE=os.path.dirname(os.path.abspath(__file__))
LLAMA_SM120=os.path.join(BASE,"llama_sm120")
STATIC=os.path.join(BASE,"static")
AI_MODELS=os.path.join(BASE,"ai_models")

LLAMA_SERVER_PATH=os.path.join(LLAMA_SM120,"llama-server.exe")
AI_MODEL_PATH=os.path.join(AI_MODELS,"Qwen3-8B-Q4_K_M.gguf")
indexHtml=os.path.join(STATIC,"index.html")


def start_llama_server():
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
def ai_chat(content):
    global chat_history
    chat_history.append({"role":"user","content":content})
    payload={
        "model":"Qwen3-8B-Q4_K_M.gguf",
        "temperature":0.7,
        "max_tokens":512,
        "stream":False,
        "messages":chat_history
    }
    try:
        res=requests.post("http://127.0.0.1:8080/v1/chat/completions",json=payload)
        res_json=res.json()
        print(res_json)
        reply=res_json["choices"][0]["message"]["content"]
        chat_history.append({"role":"assistant","content":reply})
    except:
        print("ai_history出错")
    return reply

def trim_history():
    total_chars = sum(len(msg["content"]) for msg in chat_history)
    while total_chars > MAX_HISTORY_CHARS and len(chat_history) > 3:
        if len(chat_history) >= 3:
            chat_history.pop(1)
            chat_history.pop(1)
        else:
            break
        total_chars = sum(len(msg["content"]) for msg in chat_history)
start_llama_server()


class Msg_User(BaseModel):
    content:str
@app.post("/chat")
async def app_reply(req:Msg_User):
    user_content=req.content
    reply=ai_chat(user_content)
    return {"reply":reply}
def run_server():
    uvicorn.run(app,host="127.0.0.1",port=8000)
if __name__=="__main__":
    t=threading.Thread(target=run_server,daemon=True)
    t.start()
    webview.create_window("AI伴侣",indexHtml)
    webview.start()
