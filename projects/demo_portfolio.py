import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT_DIR = os.path.expanduser("~/parsing/data")
OUT_FILE = os.path.join(OUT_DIR, "demo_portfolio.xlsx")

def create_demo():
    wb = Workbook()
    
    # --- ЛИСТ 1: Пример данных (Акции) ---
    ws1 = wb.active
    ws1.title = "Акции (Пример)"
    
    # Заголовки
    headers = ["Тикер", "Компания", "Цена (₽)", "Изм. за день (%)", "Объем"]
    ws1.append(headers)
    
    # Данные
    data = [
        ["SBER", "Сбербанк", 318.50, "+1.2%", "1.2 млрд"],
        ["GAZP", "Газпром", 165.20, "-0.5%", "800 млн"],
        ["YNDX", "Яндекс", 4200.00, "+2.4%", "300 млн"],
        ["LKOH", "Лукойл", 7100.00, "+0.1%", "150 млн"]
    ]
    for row in data:
        ws1.append(row)

    # --- ЛИСТ 2: Пример данных (Товары) ---
    ws2 = wb.create_sheet("Товары (Пример)")
    ws2.append(["Товар", "Магазин", "Цена (₽)", "Наличие", "Ссылка"])
    products = [
        ["iPhone 15", "М.Видео", 89990, "В наличии", "https://mvideo.ru/iphone15"],
        ["Samsung S24", "DNS", 74990, "В наличии", "https://dns-shop.ru/s24"],
        ["Xiaomi 14", "Ozon", 54990, "Ожидается", "https://ozon.ru/xiaomi14"],
    ]
    for row in products:
        ws2.append(row)

    # --- СТИЛИЗАЦИЯ ---
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))

    for ws in [ws1, ws2]:
        # Красим заголовки
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border
        
        # Автоширина колонок
        for col in ws.columns:
            max_length = max(len(str(cell.value)) for cell in col if cell.value)
            ws.column_dimensions[col[0].column_letter].width = max_length + 3

        # Границы для всех ячеек
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(horizontal="center")

    # Сохраняем
    wb.save(OUT_FILE)
    print(f"✅ Витрина создана: {OUT_FILE}")

if __name__ == "__main__":
    create_demo()
