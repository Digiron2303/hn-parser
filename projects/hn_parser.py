import csv
import os
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
from fake_useragent import UserAgent

URL = "https://news.ycombinator.com/"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "hn_news.csv")

os.makedirs(OUT_DIR, exist_ok=True)

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch(url: str) -> str:
    headers = {"User-Agent": UserAgent().random}
    r = httpx.get(url, headers=headers, timeout=20, follow_redirects=True)
    r.raise_for_status()
    return r.text

def parse(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    rows = []

    for tr in soup.select("tr.athing"):
        rank_el = tr.select_one(".rank")
        title_el = tr.select_one(".titleline > a")
        if not title_el:
            continue

        sub_tr = tr.find_next_sibling("tr")
        score_el = sub_tr.select_one(".score") if sub_tr else None

        # comments: ищем ссылку, в тексте которой есть "comment" или "discuss"
        comments = "0"
        if sub_tr:
            for a in sub_tr.select(".subline a"):
                txt = a.get_text(strip=True).lower()
                if "comment" in txt or "discuss" in txt:
                    comments = txt.replace("\xa0", " ").replace(" comments", "").replace(" comment", "")
                    break

        rows.append({
            "rank": rank_el.get_text(strip=True).rstrip(".") if rank_el else "",
            "title": title_el.get_text(strip=True),
            "url": title_el.get("href", ""),
            "points": score_el.get_text(strip=True).replace(" points", "") if score_el else "0",
            "comments": comments,
        })

    return rows

def save_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["rank", "title", "url", "points", "comments"])
        writer.writeheader()
        writer.writerows(rows)

def main():
    print(f"→ Скачиваю {URL}")
    html = fetch(URL)
    print(f"→ Получено {len(html)} символов")

    rows = parse(html)
    print(f"→ Найдено новостей: {len(rows)}")

    save_csv(rows, OUT_FILE)
    print(f"✅ Сохранено: {OUT_FILE}")

    for r in rows[:5]:
        print(f"  {r['rank']}. {r['title'][:60]}... | {r['points']} pts | {r['comments']} comments")

if __name__ == "__main__":
    main()
