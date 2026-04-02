import json
from typing import Dict, List
from llm_utils import ollama_chat
from models import ParsedCurriculum, UserProfile

def split_into_weeks(topics: List[str], weeks: int) -> Dict[str, List[str]]:
    blocks = min(max(weeks // 2, 4), len(topics))
    if blocks <= 0:
        return {"Week 1": topics}
    chunk_size = max(1, (len(topics) + blocks - 1) // blocks)
    plan = {}
    start = 0
    current_week = 1
    while start < len(topics):
        end = min(start + chunk_size, len(topics))
        plan[f"Week {current_week}-{min(current_week + 1, weeks)}"] = topics[start:end]
        start = end
        current_week += 2
    return plan

def generate_study_plan(profile: UserProfile, parsed: ParsedCurriculum, weekly_map: Dict[str, List[str]], course_map: Dict[str, List[Dict[str, str]]], model_name: str) -> str:
    prompt = f"""
You are an academic pathway assistant.

Create a preparation study plan based on official curriculum evidence.

User profile:
- Degree level: {profile.degree_level}
- Field: {profile.field}
- Country: {profile.country}
- Region: {profile.region}
- University: {profile.university_name}
- Background: {profile.background}
- Duration: {profile.duration_weeks} weeks

Curriculum evidence:
- Raw modules: {json.dumps(parsed.raw_modules, indent=2)}
- Normalized topics: {json.dumps(parsed.normalized_topics, indent=2)}
- Source URLs: {json.dumps(parsed.source_urls, indent=2)}

Weekly structure:
{json.dumps(weekly_map, indent=2)}

Course suggestions:
{json.dumps(course_map, indent=2)}

Instructions:
1. Start with a short explanation of how the plan was derived.
2. Mention whether it is university-specific or country-level inferred.
3. Build a week-by-week preparation plan.
4. Under each topic, include 1-2 relevant free courses if available.
5. End with a readiness checklist.
6. Do not invent links. Use only given links.
""".strip()

    return ollama_chat(
        [{"role": "system", "content": "Write clear, practical, evidence-based study plans."},
         {"role": "user", "content": prompt}],
        model=model_name,
    )
