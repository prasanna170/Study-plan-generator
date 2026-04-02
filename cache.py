import json
import os
import time
from typing import Any, Dict, Optional

CACHE_FILE = ".dynamic_cache.json"
DEFAULT_TTL_SECONDS = 7 * 24 * 60 * 60

def load_cache(cache_file: str = CACHE_FILE) -> Dict[str, Any]:
    if not os.path.exists(cache_file):
        return {}
    try:
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_cache(cache: Dict[str, Any], cache_file: str = CACHE_FILE) -> None:
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)

def get_cached(key: str, ttl_seconds: int = DEFAULT_TTL_SECONDS) -> Optional[Any]:
    cache = load_cache()
    item = cache.get(key)
    if not item:
        return None
    saved_at = item.get("saved_at", 0)
    if time.time() - saved_at > ttl_seconds:
        return None
    return item.get("data")

def set_cached(key: str, data: Any) -> None:
    cache = load_cache()
    cache[key] = {"saved_at": time.time(), "data": data}
    save_cache(cache)

def clear_cache() -> None:
    if os.path.exists(CACHE_FILE):
        os.remove(CACHE_FILE)
