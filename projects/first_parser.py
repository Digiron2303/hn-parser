import csv
import os
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
from fake_useragent import UserAgent

URL = "https://example.com"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "result.csv")

os.makedirs(OUT_DIR, exist_ok=True)

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch(url: str) -> str:
    headers = {"User-Agent": UserAgent().random}
    r = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
    r.raise_for_status()
    return r.text

def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    title = soup.title.get_text(strip=True) if soup.title else "(no title)"
    h1 = soup.find("h1")
    h1_text = h1.get_text(strip=True) if h1 else ""
    return [{
        "url": URL,
        "title": title,
        "h1": h1_text,
        "parsed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }]

def save_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def main():
    print(f"→ Скачиваю {URL}")
    html = fetch(URL)
    print(f"→ Получено {len(html)} символов")

    rows = parse(html)
    save_csv(rows, OUT_FILE)
    print(f"✅ Сохранено: {OUT_FILE}")
    for row in rows:
        print(row)

if __name__ == "__main__":
    main()
