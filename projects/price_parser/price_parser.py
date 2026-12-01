import csv
import os
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
from fake_useragent import UserAgent

# --- Настройки ---
URL = "https://www.scrapethissite.com/pages/simple/"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "countries.csv")
os.makedirs(OUT_DIR, exist_ok=True)

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch(url: str) -> str:
    headers = {"User-Agent": UserAgent().random}
    r = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
    r.raise_for_status()
    return r.text

def parse_countries(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    rows = []
    
    for country in soup.select("div.country"):
        name_el = country.select_one("h3.country-name")
        capital_el = country.select_one("span.country-capital")
        pop_el = country.select_one("span.country-population")
        area_el = country.select_one("span.country-area")
        
        if name_el:
            rows.append({
                "country": name_el.get_text(strip=True),
                "capital": capital_el.get_text(strip=True) if capital_el else "",
                "population": pop_el.get_text(strip=True) if pop_el else "",
                "area_km2": area_el.get_text(strip=True) if area_el else "",
                "parsed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
    return rows

def save_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["country", "capital", "population", "area_km2", "parsed_at"])
        writer.writeheader()
        writer.writerows(rows)

def main():
    print(f"→ Скачиваю {URL}")
    html = fetch(URL)
    rows = parse_countries(html)
    print(f"→ Найдено стран: {len(rows)}")
    
    save_csv(rows, OUT_FILE)
    print(f"✅ Данные сохранены в {OUT_FILE}")
    
    for r in rows[:3]:
        print(f"  {r['country']} — {r['capital']} ({r['population']} чел.)")

if __name__ == "__main__":
    main()
