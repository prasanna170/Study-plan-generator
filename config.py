DEFAULT_MODEL_NAME = "llama3.2"
REQUEST_TIMEOUT = 20

OFFICIAL_DOMAIN_HINTS = [
    ".edu",
    ".ac.uk",
    ".ac.in",
    ".edu.in",
    ".edu.au",
    ".edu.sg",
    ".edu.my",
    ".ac.jp",
    ".ac.kr",
    ".ac.nz",
]

UNIVERSITY_PAGE_KEYWORDS = [
    "programme",
    "program",
    "course",
    "curriculum",
    "syllabus",
    "module",
    "catalog",
    "handbook",
    "degree",
    "bsc",
    "bachelor",
    "msc",
    "master",
]

COURSE_PROVIDER_DOMAINS = [
    "khanacademy.org",
    "ocw.mit.edu",
    "cs50.harvard.edu",
    "kaggle.com",
    "coursera.org",
    "edx.org",
    "open.edu",
    "nptel.ac.in",
    "futurelearn.com",
    "swayam.gov.in",
    "freecodecamp.org",
    "developer.mozilla.org",
    "developers.google.com",
    "learn.microsoft.com",
    "skillsbuild.org",
    "openstax.org",
]

NORMALIZED_TOPIC_MAP = {
    "calculus": ["calculus", "mathematical analysis"],
    "linear algebra": ["linear algebra", "matrix algebra"],
    "probability": ["probability"],
    "statistics": ["statistics", "statistical methods", "quantitative methods"],
    "programming fundamentals": ["programming", "introduction to programming", "coding fundamentals"],
    "python": ["python", "python programming"],
    "sql": ["sql", "databases", "database systems", "relational databases"],
    "data structures": ["data structures"],
    "algorithms": ["algorithms"],
    "machine learning": ["machine learning", "artificial intelligence"],
    "data analysis": ["data analysis", "data analytics"],
    "data visualization": ["data visualization", "visualisation"],
    "research methods": ["research methods", "research skills"],
    "project": ["project", "capstone", "dissertation"],
}
