from typing import List
from config import NORMALIZED_TOPIC_MAP

def normalize_modules_to_topics(modules: List[str]) -> List[str]:
    normalized = []
    seen = set()
    for module in modules:
        m = module.lower()
        mapped = None
        for canonical, variants in NORMALIZED_TOPIC_MAP.items():
            if canonical in m or any(v in m for v in variants):
                mapped = canonical
                break
        mapped = mapped or module.strip()
        if mapped not in seen:
            normalized.append(mapped)
            seen.add(mapped)
    return normalized
