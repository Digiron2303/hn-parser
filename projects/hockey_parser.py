import csv
import os
from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_fixed
from fake_useragent import UserAgent

URL = "https://www.scrapethissite.com/pages/forms/"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "hockey_teams.csv")
os.makedirs(OUT_DIR, exist_ok=True)

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch(url: str) -> str:
    headers = {"User-Agent": UserAgent().random}
    r = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
    r.raise_for_status()
    return r.text

def parse_teams(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    rows = []
    
    for tr in soup.select("table.table tr.team"):
        team_el = tr.select_one("td.name")
        year_el = tr.select_one("td.year")
        wins_el = tr.select_one("td.wins")
        losses_el = tr.select_one("td.losses")
        ot_el = tr.select_one("td.ot-losses")
        win_pct_el = tr.select_one("td.pct")
        gf_el = tr.select_one("td.gf")
        ga_el = tr.select_one("td.ga")
        diff_el = tr.select_one("td.diff")
        
        if team_el:
            rows.append({
                "team": team_el.get_text(strip=True),
                "year": year_el.get_text(strip=True) if year_el else "",
                "wins": wins_el.get_text(strip=True) if wins_el else "",
                "losses": losses_el.get_text(strip=True) if losses_el else "",
                "ot_losses": ot_el.get_text(strip=True) if ot_el else "",
                "win_pct": win_pct_el.get_text(strip=True) if win_pct_el else "",
                "goals_for": gf_el.get_text(strip=True) if gf_el else "",
                "goals_against": ga_el.get_text(strip=True) if ga_el else "",
                "diff": diff_el.get_text(strip=True) if diff_el else "",
                "parsed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
    return rows

def save_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def main():
    print(f"→ Скачиваю {URL}")
    html = fetch(URL)
    rows = parse_teams(html)
    print(f"→ Найдено команд: {len(rows)}")
    
    if rows:
        save_csv(rows, OUT_FILE)
        print(f"✅ Сохранено: {OUT_FILE}")
        for r in rows[:3]:
            print(f"  {r['team']} ({r['year']}) — {r['wins']} побед")
    else:
        print("❌ Данные не найдены. Проверьте селекторы.")

if __name__ == "__main__":
    main()
