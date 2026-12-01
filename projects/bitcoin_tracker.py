import csv
import os
from datetime import datetime

import httpx

# --- Настройки ---
API_URL = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd,rub"
OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "bitcoin_history.csv")
os.makedirs(OUT_DIR, exist_ok=True)

def fetch_price() -> dict:
    print("→ Запрашиваю курс биткоина...")
    r = httpx.get(API_URL, timeout=15)
    r.raise_for_status()
    return r.json()

def save_to_csv(data: dict, path: str) -> None:
    btc = data.get("bitcoin", {})
    usd = btc.get("usd")
    rub = btc.get("rub")

    if not usd:
        print("❌ Не удалось получить данные.")
        return

    file_exists = os.path.isfile(path)

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "usd", "rub"])

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([now, usd, rub])

    print(f"✅ Данные добавлены: {usd} USD / {rub} RUB")

    # Отправляем уведомление на телефон
    os.system(f'termux-notification --title "Bitcoin Update" --content "{usd} USD / {rub} RUB"')

def main():
    data = fetch_price()
    save_to_csv(data, OUT_FILE)

if __name__ == "__main__":
    main()
