import csv
import os
from datetime import datetime

import httpx

API_URL = "https://open.er-api.com/v6/latest/USD"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "currency_rates.csv")

os.makedirs(OUT_DIR, exist_ok=True)

def fetch_rates(url: str) -> dict:
    print(f"→ Запрос к API: {url}")
    r = httpx.get(url, timeout=15)
    r.raise_for_status()
    return r.json()

def save_to_csv(data: dict, path: str) -> None:
    rates = data.get("rates", {})
    currencies = ["RUB", "EUR", "CNY", "GBP", "KZT"]
    
    file_exists = os.path.isfile(path)
    
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "base", "currency", "rate"])
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for c in currencies:
            if c in rates:
                writer.writerow([now, "USD", c, rates[c]])
    
    print(f"✅ Данные сохранены в {path}")

def main():
    data = fetch_rates(API_URL)
    print(f"Данные обновлены: {data.get('time_last_update_utc', 'время неизвестно')}")
    save_to_csv(data, OUT_FILE)

if __name__ == "__main__":
    main()
