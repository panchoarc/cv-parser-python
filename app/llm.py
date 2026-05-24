import os
import time
from ollama import Client

from app.config import OLLAMA_HOST, OLLAMA_MODEL

_client = None


def get_llm_client():
    global _client
    if _client is None:
        _client = Client(host=OLLAMA_HOST)
    return _client


def call_llm(prompt: str, text: str) -> str:

    print(f"LLM CALL - Model: {OLLAMA_MODEL}, Host: {OLLAMA_HOST}")
    response = get_llm_client().chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
        options={"temperature": 0, "response_format": "json"},
        think=False,
    )

    content = response.get("message", {}).get("content")

    if not content:
        raise ValueError("Empty response from model")

    return content.strip()


import re


def clean_llm_json(response: str) -> str:
    if not response:
        raise ValueError("Empty LLM response")

    response = response.strip()

    # Extrae contenido entre ```json ... ```
    match = re.search(r"```json\s*(.*?)\s*```", response, re.DOTALL)
    if match:
        return match.group(1).strip()

    # Si no hay bloques, intenta usar el texto directo
    return response
