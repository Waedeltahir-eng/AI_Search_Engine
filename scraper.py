import requests
from bs4 import BeautifulSoup
import re
def fetch_page(url, timeout=10):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return {"success": True, "html": response.text, "url": url}
    except requests.RequestException as e:
        return {"success": False, "error": str(e), "url": url}

def clean_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    title = soup.find("title")
    title_text = title.get_text(strip=True) if title else "No title"
    headings = [f"[{t.name.upper()}] {t.get_text(strip=True)}" for t in soup.find_all(["h1","h2","h3"]) if t.get_text(strip=True)]
    body_text = re.sub(r"\s+", " ", soup.get_text(separator=" ", strip=True)).strip()[:3000]
    return {"title": title_text, "headings": headings[:10], "body_text": body_text}

def scrape_and_structure(url):
    result = fetch_page(url)
    if not result["success"]:
        return {"success": False, "error": result["error"], "url": url}
    return {"success": True, "url": url, "raw_content": clean_html(result["html"])}