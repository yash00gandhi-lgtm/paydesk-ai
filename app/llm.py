import os
import time
import httpx
from dotenv import load_dotenv

load_dotenv()

FALLBACK = "AI अभी व्यस्त है, कुछ देर बाद फिर कोशिश करें।"


def ask_llm(system_prompt: str, question: str) -> str:
    base = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("LLM_MODEL") or os.getenv("OPENROUTER_MODEL")
    for attempt in range(3):
        try:
            resp = httpx.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": question},
                    ],
                },
                timeout=90,
            )
            data = resp.json()
        except Exception:
            data = {}
        if "choices" in data:
            content = data["choices"][0]["message"].get("content")
            if content:
                return content
        time.sleep(2 * (attempt + 1))
    return FALLBACK