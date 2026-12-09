import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen2.5:3b"


def chat_with_ollama(messages, tools=None):
    """Send messages to the local Ollama model."""

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False
    }

    if tools:
        payload["tools"] = tools

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()["message"]


if __name__ == "__main__":
    messages = [
        {
            "role": "user",
            "content": "What is the capital of India?"
        }
    ]

    result = chat_with_ollama(messages)

    print("========== OLLAMA RESPONSE ==========")
    print(result["content"])