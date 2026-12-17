import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ключ DeepSeek (пока вставим прямо сюда, потом вынесем в настройки Render)
DEEPSEEK_KEY = os.getenv("DEEPSEEK_KEY", "ВСТАВЬ_СЮДА_КЛЮЧ_ОТ_DEEPSEEK")

client = OpenAI(
    api_key=DEEPSEEK_KEY,
    base_url="https://api.deepseek.com/v1"
)

class GenRequest(BaseModel):
    idea: str
    type: str

PROMPTS = {
    "script": "Ты — сценарист вирусных YouTube Shorts. Пиши на русском, динамично, с крючком. Разбей на 5 сцен: 0-3с, 3-10с, 10-18с, 18-25с, 25-30с.",
    "facts": "Ты — генератор фактов. Выдай 5 коротких, шокирующих фактов по теме. На русском, с эффектом 'ничего себе'.",
    "avatar": "Ты — промпт-инженер. Преврати идею в промпт на английском для генератора картинок. Формат 1:1, детализированно, стиль под задачу."
}

@app.post("/generate")
async def generate(req: GenRequest):
    system_prompt = PROMPTS.get(req.type, PROMPTS["script"])
    
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.idea}
        ]
    )
    
    return {"result": resp.choices[0].message.content}

@app.get("/")
def root():
    return {"status": "OK", "message": "Content Bakery Backend is running"}
import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    uvicorn.run(app, host="0.0.0.0", port=port)
