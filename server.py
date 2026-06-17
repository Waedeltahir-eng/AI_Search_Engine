from flask import Flask, request, jsonify
from flask_cors import CORS
from scraper import scrape_and_structure
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

def search_web(query, num_results=6):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        response = requests.post("https://html.duckduckgo.com/html/", data={"q": query}, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        results = []
        for result in soup.select(".result")[:num_results]:
            title_tag = result.select_one(".result__title a")
            snippet_tag = result.select_one(".result__snippet")
            if not title_tag:
                continue
            href = title_tag.get("href", "")
            if "uddg=" in href:
                from urllib.parse import unquote
                href = unquote(href.split("uddg=")[-1].split("&")[0])
            if href.startswith("http"):
                results.append({"title": title_tag.get_text(strip=True), "url": href, "snippet": snippet_tag.get_text(strip=True) if snippet_tag else ""})
        return results
    except Exception as e:
        return [{"error": str(e)}]

@app.route("/api/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Query required"}), 400
    return jsonify({"query": query, "results": search_web(query)})

@app.route("/api/scrape", methods=["POST"])
def scrape():
    data = request.get_json()
    url = (data or {}).get("url", "").strip()
    if not url:
        return jsonify({"error": "URL required"}), 400
    return jsonify(scrape_and_structure(url))

@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    print("🚀 Server running on http://localhost:5000")
    app.run(debug=True, port=5000)