from typing import Dict, List
import requests
from bs4 import BeautifulSoup
from cache import get_cached, set_cached
from config import COURSE_PROVIDER_DOMAINS, REQUEST_TIMEOUT

def detect_provider(url: str) -> str:
    u = url.lower()
    mapping = {
        "khanacademy.org": "Khan Academy",
        "ocw.mit.edu": "MIT OpenCourseWare",
        "cs50.harvard.edu": "Harvard CS50",
        "kaggle.com": "Kaggle",
        "coursera.org": "Coursera",
        "edx.org": "edX",
        "open.edu": "OpenLearn",
        "nptel.ac.in": "NPTEL",
        "futurelearn.com": "FutureLearn",
        "swayam.gov.in": "SWAYAM",
        "freecodecamp.org": "freeCodeCamp",
        "developer.mozilla.org": "MDN",
        "developers.google.com": "Google Developers",
        "learn.microsoft.com": "Microsoft Learn",
        "skillsbuild.org": "IBM SkillsBuild",
        "openstax.org": "OpenStax",
    }
    for domain, name in mapping.items():
        if domain in u:
            return name
    return "Unknown"

def provider_score(url: str, title: str) -> int:
    score = 0
    u = url.lower()
    t = title.lower()
    for domain in COURSE_PROVIDER_DOMAINS:
        if domain in u:
            score += 12
    for word in ["free", "course", "learn", "intro", "basics", "introduction"]:
        if word in t:
            score += 2
    return score

def search_courses_for_topic(topic: str, max_results: int = 5) -> List[Dict[str, str]]:
    cache_key = f"courses::{topic.lower()}::{max_results}"
    cached = get_cached(cache_key)
    if cached is not None:
        return cached
    providers_query = " OR ".join([f"site:{d}" for d in COURSE_PROVIDER_DOMAINS])
    query = f"{topic} free course ({providers_query})"
    url = "https://html.duckduckgo.com/html/"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.post(url, data={"q": query}, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except Exception:
        return []
    soup = BeautifulSoup(response.text, "html.parser")
    results = []
    for a in soup.select("a.result__a"):
        href = a.get("href", "").strip()
        title = a.get_text(" ", strip=True)
        if not href:
            continue
        results.append({"title": title, "provider": detect_provider(href), "url": href, "score": provider_score(href, title)})
    dedup = {}
    for r in results:
        dedup[r["url"]] = r
    ranked = sorted(dedup.values(), key=lambda x: x["score"], reverse=True)
    final = ranked[:max_results]
    for i, item in enumerate(final, start=1):
        item["rank"] = i
    set_cached(cache_key, final)
    return final

def fetch_course_map(topics: List[str], max_results: int = 3) -> Dict[str, List[Dict[str, str]]]:
    return {topic: search_courses_for_topic(topic, max_results=max_results) for topic in topics}
