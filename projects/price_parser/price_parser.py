import os
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
from fake_useragent import UserAgent
from openpyxl import Workbook

URL = "https://www.scrapethissite.com/pages/simple/"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "countries.xlsx")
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

def save_to_excel(rows: list[dict], path: str) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Countries"

    # Заголовки
    headers = ["country", "capital", "population", "area_km2", "parsed_at"]
    ws.append(headers)

    # Данные
    for r in rows:
        ws.append([r["country"], r["capital"], r["population"], r["area_km2"], r["parsed_at"]])

    # Автоширина колонок (для красоты)
    for col in ws.columns:
        max_length = max(len(str(cell.value)) for cell in col if cell.value)
        ws.column_dimensions[col[0].column_letter].width = max_length + 2

    wb.save(path)
    print(f"✅ Excel сохранен: {path}")

def main():
    print(f"→ Скачиваю {URL}")
    html = fetch(URL)
    rows = parse_countries(html)
    print(f"→ Найдено стран: {len(rows)}")
    save_to_excel(rows, OUT_FILE)

if __name__ == "__main__":
    main()
