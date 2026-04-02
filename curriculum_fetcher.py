import io
from typing import List, Tuple
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from config import REQUEST_TIMEOUT
from models import CurriculumSource

def fetch_html_text(url: str) -> Tuple[str, str]:
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for bad in soup(["script", "style", "noscript"]):
        bad.extract()
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    text = soup.get_text("\n", strip=True)
    return title, text

def fetch_pdf_text(url: str) -> Tuple[str, str]:
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    pdf_bytes = io.BytesIO(response.content)
    reader = PdfReader(pdf_bytes)
    all_text = []
    for page in reader.pages[:20]:
        try:
            all_text.append(page.extract_text() or "")
        except Exception:
            continue
    return url.split("/")[-1], "\n".join(all_text)

def fetch_curriculum_texts(sources: List[CurriculumSource]) -> List[dict]:
    items = []
    for src in sources:
        try:
            if src.source_type == "pdf":
                title, text = fetch_pdf_text(src.url)
            else:
                title, text = fetch_html_text(src.url)
            items.append({"title": title, "url": src.url, "source_type": src.source_type, "domain": src.domain, "text": text[:120000]})
        except Exception:
            continue
    return items
