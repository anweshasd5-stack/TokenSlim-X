import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

key = os.environ.get("LLM_API_KEY", "")
base = os.environ.get("LLM_BASE_URL") or None
configured_model = os.environ.get("LLM_MODEL", "")

print("API key loaded:", bool(key) and key != "your_key_here")
print("Configured model:", configured_model)

client = OpenAI(
    api_key=key,
    base_url=base,
    timeout=30.0,
    max_retries=0
)

models = list(dict.fromkeys([
    configured_model,
    "gemini-flash-latest"
]))

for model in models:
    if not model:
        continue

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "Reply with: TokenSlim online"}
            ],
            temperature=0
        )

        print("WORKS:", model)
        print("Response:", response.choices[0].message.content)

    except Exception as error:
        print("FAILED:", model)
        print(type(error).__name__, str(error)[:500])
