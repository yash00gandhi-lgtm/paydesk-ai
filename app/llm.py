import os
import time
import httpx
from dotenv import load_dotenv

load_dotenv()


def ask_llm(system_prompt: str, question: str) -> str:
    for attempt in range(4):
        resp = httpx.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}"},
            json={
                "model": os.getenv("OPENROUTER_MODEL"),
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question},
                ],
            },
            timeout=90,
        )
        data = resp.json()
        if "choices" in data:
            content = data["choices"][0]["message"].get("content")
            if content:
                return content
        time.sleep(2 * (attempt + 1))
    return "AI अभी व्यस्त है, कुछ देर बाद फिर कोशिश करें।"