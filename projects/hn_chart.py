import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- пути ---
DATA_DIR = os.path.expanduser("~/parsing/data")
IN_FILE = os.path.join(DATA_DIR, "hn_news.csv")
OUT_FILE = os.path.join(DATA_DIR, "hn_top10.png")

# --- чтение CSV ---
def load_rows(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

# --- построение графика ---
def build_chart(rows: list[dict], out_path: str) -> None:
    # берём топ-10 по очкам
    rows = [r for r in rows if r["points"].isdigit()]
    rows.sort(key=lambda r: int(r["points"]), reverse=True)
    top = rows[:10]

    titles = [r["title"][:45] + ("…" if len(r["title"]) > 45 else "") for r in top]
    points = [int(r["points"]) for r in top]

    # горизонтальная диаграмма (снизу вверх — самые популярные сверху)
    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    colors = plt.cm.viridis([p / max(points) for p in points])
    bars = ax.barh(titles[::-1], points[::-1], color=colors[::-1], edgecolor="black", linewidth=0.5)

    # подписи значений на столбцах
    for bar, p in zip(bars, points[::-1]):
        ax.text(bar.get_width() + max(points) * 0.01, bar.get_y() + bar.get_height() / 2,
                f"{p}", va="center", fontsize=9)

    ax.set_xlabel("Очки (points)", fontsize=11)
    ax.set_title("Hacker News: топ-10 новостей по очкам", fontsize=14, fontweight="bold", pad=15)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, max(points) * 1.15)

    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"✅ График сохранён: {out_path}")

# --- точка входа ---
def main():
    if not os.path.exists(IN_FILE):
        print(f"❌ Нет файла {IN_FILE}. Сначала запусти hn_parser.py")
        return
    rows = load_rows(IN_FILE)
    print(f"→ Загружено новостей: {len(rows)}")
    build_chart(rows, OUT_FILE)

if __name__ == "__main__":
    main()
