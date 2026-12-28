import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load config from .env
load_dotenv()

# 2. Point the OpenAI SDK at your local Ollama /v1 endpoint
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
)

# 3. Send a chat completion request
response = client.chat.completions.create(
    model=os.getenv("LLM_MODEL"),
    temperature=0,
    reasoning_effort="none",  # Disables Qwen3 thinking mode on Ollama's /v1 API
    messages=[
        {"role": "system", "content": "You are a concise, senior software engineer."},
        {"role": "user", "content": "Explain the difference between a REST API and an RPC API in 2 sentences."},
    ],
)

# 4. Inspect the output and token accounting
print("Reply:\n", response.choices[0].message.content)
print("\nToken Usage:", response.usage)