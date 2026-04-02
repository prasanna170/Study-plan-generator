import re
from collections import Counter
from typing import List

from llm_utils import ollama_chat, safe_json_load

def extract_modules_fallback(curriculum_items: List[dict]) -> List[str]:
    """
    Fallback extraction when LLM JSON parsing fails.
    Uses simple line-based heuristics.
    """
    text_blob = "\n".join(item.get("text", "") for item in curriculum_items)

    lines = text_blob.splitlines()
    candidates = []

    keywords = [
        "mathematics", "calculus", "algebra", "statistics", "probability",
        "programming", "python", "database", "sql", "data structures",
        "algorithms", "machine learning", "artificial intelligence",
        "data analysis", "visualization", "research", "project",
        "computer science", "software", "engineering", "physics",
        "chemistry", "biology", "economics", "accounting", "marketing",
        "cyber security", "network", "operating systems"
    ]

    for line in lines:
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        if len(line) < 4 or len(line) > 120:
            continue

        lower = line.lower()
        if any(k in lower for k in keywords):
            candidates.append(line)

    cleaned = []
    seen = set()
    for c in candidates:
        c = re.sub(r"^[\-\•\*\d\.\)\( ]+", "", c).strip()
        if c and c.lower() not in seen:
            cleaned.append(c)
            seen.add(c.lower())

    return cleaned[:20]

def extract_modules_llm(curriculum_items: List[dict], field: str, model_name: str) -> List[str]:
    compact = []
    for item in curriculum_items:
        compact.append(
            {
                "title": item["title"],
                "url": item["url"],
                "text": item["text"][:12000],
            }
        )

    prompt = f"""
You are extracting university curriculum topics.

Field: {field}

From the following official curriculum/programme texts, extract module names or core subjects.

Return ONLY valid JSON in exactly this format:
{{
  "modules": [
    "module 1",
    "module 2"
  ]
}}

Rules:
- Output must be valid JSON only
- No explanation
- No markdown
- No text before or after JSON
- Focus on core required subjects/modules
- Remove duplicates
- Prefer academic subjects over admin text
- Keep each item short
- 8 to 25 items maximum

Data:
{compact}
""".strip()

    try:
        raw = ollama_chat(
            [
                {"role": "system", "content": "Return valid JSON only. No markdown. No explanation."},
                {"role": "user", "content": prompt},
            ],
            model=model_name,
        )
        data = safe_json_load(raw)
        modules = data.get("modules", [])
    except Exception:
        retry_prompt = f"""
Extract only module names from this curriculum text.

Return valid JSON only:
{{"modules":["module 1","module 2"]}}

No explanation. No markdown. No extra text.

Field: {field}
Data: {compact}
""".strip()

        try:
            raw = ollama_chat(
                [
                    {"role": "system", "content": "JSON only."},
                    {"role": "user", "content": retry_prompt},
                ],
                model=model_name,
            )
            data = safe_json_load(raw)
            modules = data.get("modules", [])
        except Exception:
            modules = extract_modules_fallback(curriculum_items)

    cleaned = []
    seen = set()

    for m in modules:
        m = re.sub(r"\s+", " ", str(m)).strip()
        if m and m.lower() not in seen:
            cleaned.append(m)
            seen.add(m.lower())

    return cleaned[:25]

def aggregate_common_topics(normalized_topics: List[str], min_frequency: int = 1) -> List[str]:
    counter = Counter(normalized_topics)
    ranked = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
    return [topic for topic, freq in ranked if freq >= min_frequency]
