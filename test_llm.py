import os
import httpx
from dotenv import load_dotenv

load_dotenv()

resp = httpx.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}"},
    json={
        "model": "prime-intellect/intellect-4:free",
        "messages": [{"role": "user", "content": "एक लाइन में नमस्ते बोलो"}],
    },
    timeout=60,
)
print(resp.json())