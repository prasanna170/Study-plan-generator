import json
import re
from typing import Any, Dict, List
import ollama

def ollama_chat(messages: List[Dict[str, str]], model: str) -> str:
    response = ollama.chat(model=model, messages=messages)
    return response["message"]["content"]

def safe_json_load(text: str) -> Dict[str, Any]:
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fence_match:
        return json.loads(fence_match.group(1))

    obj_match = re.search(r"(\{.*\})", text, flags=re.DOTALL)
    if obj_match:
        candidate = obj_match.group(1)
        return json.loads(candidate)

    lines = [line.strip(" -*•\t") for line in text.splitlines() if line.strip()]
    if lines:
        return {"modules": lines[:20]}

    raise ValueError("Could not parse JSON from model output.")
