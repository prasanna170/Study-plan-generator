from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class UserProfile:
    degree_level: str
    field: str
    country: str
    region: str
    university_name: Optional[str]
    budget: str
    mode: str
    background: str
    duration_weeks: int

@dataclass
class CurriculumSource:
    title: str
    url: str
    source_type: str
    domain: str
    score: int = 0

@dataclass
class ParsedCurriculum:
    source_urls: List[str] = field(default_factory=list)
    raw_modules: List[str] = field(default_factory=list)
    normalized_topics: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
