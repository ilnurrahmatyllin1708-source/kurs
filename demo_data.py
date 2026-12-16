"""
Вспомогательный скрипт для подготовки демонстрационных данных.

Создаёт в папке проекта файлы categories.txt, purchases.txt и settings.txt
с примером списка покупок. Используется для быстрой подготовки скриншотов
и проверки работы программы. Внимание: существующие файлы данных будут
перезаписаны.
"""

import os

from models import Category, PurchaseItem
from storage import save_categories, save_items, save_budget

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES_PATH = os.path.join(BASE_DIR, "categories.txt")
ITEMS_PATH = os.path.join(BASE_DIR, "purchases.txt")
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.txt")


def create_demo_data():
    """Формирует демонстрационные категории, товары и бюджет."""
    categories = [
        Category(1, "Молочные продукты"),
        Category(2, "Бакалея"),
        Category(3, "Бытовая химия"),
    ]
    items = [
        PurchaseItem(1, "Молоко 3,2%", 89.90, 2, 1, False),
        PurchaseItem(2, "Гречка", 64.50, 1, 2, True),
        PurchaseItem(3, "Средство для посуды", 219.00, 1, 3, False),
        PurchaseItem(4, "Хлеб", 40.00, 1, 1, False),
    ]
    save_categories(categories, CATEGORIES_PATH)
    save_items(items, ITEMS_PATH)
    save_budget(1000.00, SETTINGS_PATH)
    print("Демонстрационные данные созданы:")
    print("  категорий: {}".format(len(categories)))
    print("  товаров: {}".format(len(items)))
    print("  лимит бюджета: 1000.00")


if __name__ == "__main__":
    create_demo_data()
