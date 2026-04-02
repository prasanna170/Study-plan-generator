from typing import Any, Dict
from llm_utils import ollama_chat, safe_json_load
from models import UserProfile

def extract_profile_llm(user_text: str, model_name: str) -> Dict[str, Any]:
    prompt = f"""
Extract study-planning fields from the user request and return ONLY valid JSON.

Required keys:
- degree_level: one of ["bachelors", "masters", "phd", "certificate", "general"]
- field: lowercase string
- country: country if specified, else ""
- region: region if specified, else ""
- university_name: exact institution name if specified, else ""
- budget: one of ["free", "paid", "any"]
- mode: one of ["online", "offline", "any"]
- background: one of ["beginner", "intermediate", "advanced"]
- duration_weeks: integer

Rules:
- Keep university_name empty if not provided.
- Keep country empty if not provided.
- region can be like "Europe", "Asia", "US", "UK", etc.
- Default degree_level = "bachelors"
- Default budget = "free"
- Default mode = "online"
- Default background = "beginner"
- Default duration_weeks = 12

User request:
{user_text}
""".strip()

    raw = ollama_chat(
        [{"role": "system", "content": "Return only JSON."},
         {"role": "user", "content": prompt}],
        model=model_name,
    )
    return safe_json_load(raw)

def normalize_profile(profile: Dict[str, Any]) -> UserProfile:
    try:
        duration_weeks = int(profile.get("duration_weeks", 12))
    except Exception:
        duration_weeks = 12

    return UserProfile(
        degree_level=str(profile.get("degree_level", "bachelors")).lower().strip(),
        field=str(profile.get("field", "")).lower().strip(),
        country=str(profile.get("country", "")).strip(),
        region=str(profile.get("region", "")).strip(),
        university_name=(str(profile.get("university_name", "")).strip() or None),
        budget=str(profile.get("budget", "free")).lower().strip(),
        mode=str(profile.get("mode", "online")).lower().strip(),
        background=str(profile.get("background", "beginner")).lower().strip(),
        duration_weeks=max(4, min(duration_weeks, 52)),
    )
