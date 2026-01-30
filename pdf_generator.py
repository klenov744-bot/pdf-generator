"""
PDF-генератор счёта на основе CSV и HTML-шаблона.
Использует Jinja2 для подстановки данных и WeasyPrint для генерации PDF.
"""

import csv
from pathlib import Path
from datetime import datetime

from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML


# Пути к файлам и папкам
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
OUTPUT_DIR = BASE_DIR / "output"

CSV_PATH = DATA_DIR / "products.csv"
TEMPLATE_NAME = "invoice_template.html"


def load_products(csv_path: Path) -> list[dict]:
    """Читает товары из CSV-файла."""
    products = []
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            products.append({
                "product_id": row["product_id"],
                "product_name": row["product_name"],
                "price": float(row["price"]),
                "quantity": int(row["quantity"]),
            })
    return products


def render_template(template_dir: Path, template_name: str, context: dict) -> str:
    """Загружает HTML-шаблон и подставляет данные через Jinja2."""
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template(template_name)
    return template.render(**context)


def generate_pdf(html_content: str, output_path: Path) -> None:
    """Генерирует PDF из HTML и сохраняет в указанный файл."""
    HTML(string=html_content, base_url=str(BASE_DIR)).write_pdf(output_path)


def main() -> None:
    # Читаем товары из CSV
    products = load_products(CSV_PATH)
    if not products:
        print("В CSV нет данных о товарах.")
        return

    # Считаем итоговую сумму
    total = sum(p["price"] * p["quantity"] for p in products)

    # Данные для шаблона
    context = {
        "products": products,
        "total": total,
        "invoice_number": "INV-2025-001",
        "invoice_date": datetime.now().strftime("%d.%m.%Y"),
        "company_name": "ООО «Пример»",
        "company_address": "г. Москва, ул. Примерная, д. 1, офис 100",
        "company_phone": "+7 (495) 123-45-67",
        "client_name": "Иванов Иван Иванович",
        "client_address": "г. Москва, ул. Клиентская, д. 5, кв. 10",
        "client_email": "client@example.com",
    }

    # Рендерим HTML из шаблона
    html_content = render_template(TEMPLATES_DIR, TEMPLATE_NAME, context)

    # Сохраняем PDF в output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "invoice.pdf"
    generate_pdf(html_content, output_path)

    print(f"PDF успешно создан: {output_path}")


if __name__ == "__main__":
    main()
