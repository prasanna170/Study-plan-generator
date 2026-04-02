from typing import List
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from cache import get_cached, set_cached
from config import OFFICIAL_DOMAIN_HINTS, REQUEST_TIMEOUT, UNIVERSITY_PAGE_KEYWORDS
from models import CurriculumSource, UserProfile

def is_official_domain(url: str) -> bool:
    domain = urlparse(url).netloc.lower()
    return any(hint in domain for hint in OFFICIAL_DOMAIN_HINTS)

def page_score(url: str, title: str) -> int:
    score = 0
    u = url.lower()
    t = title.lower()
    if is_official_domain(url):
        score += 20
    for kw in UNIVERSITY_PAGE_KEYWORDS:
        if kw in u:
            score += 4
        if kw in t:
            score += 3
    if ".pdf" in u:
        score += 8
    return score

def duckduckgo_search(query: str, max_results: int = 10) -> List[dict]:
    cache_key = f"ddg::{query}::{max_results}"
    cached = get_cached(cache_key)
    if cached is not None:
        return cached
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
        if href:
            results.append({"title": title, "url": href})
    set_cached(cache_key, results[:max_results])
    return results[:max_results]

def rank_sources(results: List[dict], max_results: int = 6) -> List[CurriculumSource]:
    scored = []
    for r in results:
        score = page_score(r["url"], r["title"])
        scored.append((score, r))
    ranked = sorted(scored, key=lambda x: x[0], reverse=True)[:max_results]
    final = []
    for score, r in ranked:
        url = r["url"]
        source_type = "pdf" if ".pdf" in url.lower() else "html"
        domain = urlparse(url).netloc.lower()
        final.append(CurriculumSource(title=r["title"], url=url, source_type=source_type, domain=domain, score=score))
    return final

def find_university_specific_sources(profile: UserProfile, max_results: int = 6) -> List[CurriculumSource]:
    query = f'{profile.university_name} {profile.field} {profile.degree_level} syllabus curriculum modules'
    results = duckduckgo_search(query, max_results=20)
    return rank_sources(results, max_results=max_results)

def find_country_level_sources(profile: UserProfile, max_results: int = 10) -> List[CurriculumSource]:
    if profile.country:
        query = f'{profile.field} {profile.degree_level} syllabus curriculum university {profile.country}'
    elif profile.region:
        query = f'{profile.field} {profile.degree_level} syllabus curriculum university {profile.region}'
    else:
        query = f'{profile.field} {profile.degree_level} university syllabus curriculum'
    results = duckduckgo_search(query, max_results=30)
    return rank_sources(results, max_results=max_results)

def find_curriculum_sources(profile: UserProfile, max_results: int = 6) -> List[CurriculumSource]:
    if profile.university_name:
        uni_sources = find_university_specific_sources(profile, max_results=max_results)
        if len(uni_sources) >= 2:
            return uni_sources
    return find_country_level_sources(profile, max_results=max_results)
