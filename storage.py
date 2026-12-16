"""
Модуль сохранения и загрузки данных приложения «Список покупок».

Данные хранятся в обычных текстовых файлах UTF-8:
    categories.txt - категории, формат строки: id;название;
    purchases.txt  - товары, формат строки:
                     id;название;цена;количество;id_категории;статус;
    settings.txt   - настройки, формат строки: budget;значение;
    report.txt     - текстовый отчёт, формируется по запросу пользователя.

Некорректные строки при загрузке не приводят к аварийному завершению:
они пропускаются, а их количество возвращается вызывающей стороне.
"""

import os

from models import Category, PurchaseItem, SEPARATOR, format_money


def parse_int(text):
    """Преобразует строку в целое положительное число.

    Возвращает int или None, если строка не является целым положительным
    числом. Проверка выполняется через isdigit, без аварийного завершения.
    """
    value = str(text).strip()
    if value == "" or not value.isdigit():
        return None
    number = int(value)
    if number <= 0:
        return None
    return number


def parse_price(text):
    """Преобразует строку в положительное дробное число (цену).

    Принимает точку или запятую как разделитель дробной части, результат
    округляется до двух знаков после запятой. Возвращает float или None,
    если строка не является корректной ценой.
    """
    value = str(text).strip().replace(",", ".")
    if value == "":
        return None
    parts = value.split(".")
    if len(parts) > 2:
        return None
    for part in parts:
        if part == "" or not part.isdigit():
            return None
    number = round(float(value), 2)
    if number <= 0:
        return None
    return number


def load_categories(path):
    """Загружает категории из файла.

    Возвращает пару (categories, skipped), где categories - список
    объектов Category, skipped - количество пропущенных некорректных строк
    (включая строки с повторяющимся идентификатором). Отсутствующий файл
    считается пустым.
    """
    categories = []
    skipped = 0
    seen_ids = {}
    if not os.path.exists(path):
        return categories, skipped

    with open(path, "r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if line == "":
                continue
            parts = line.split(SEPARATOR)
            if len(parts) != 2:
                skipped += 1
                continue
            category_id = parse_int(parts[0])
            name = parts[1].strip()
            if category_id is None or name == "":
                skipped += 1
                continue
            if category_id in seen_ids:
                skipped += 1
                continue
            seen_ids[category_id] = True
            categories.append(Category(category_id, name))
    return categories, skipped


def load_items(path):
    """Загружает товары из файла.

    Возвращает пару (items, skipped), где items - список объектов
    PurchaseItem, skipped - количество пропущенных некорректных строк
    (включая строки с повторяющимся идентификатором). Отсутствующий файл
    считается пустым.
    """
    items = []
    skipped = 0
    seen_ids = {}
    if not os.path.exists(path):
        return items, skipped

    with open(path, "r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if line == "":
                continue
            parts = line.split(SEPARATOR)
            if len(parts) != 6:
                skipped += 1
                continue
            item_id = parse_int(parts[0])
            title = parts[1].strip()
            price = parse_price(parts[2])
            quantity = parse_int(parts[3])
            category_id = parse_int(parts[4])
            status = parts[5].strip()

            is_bought = False
            status_is_valid = True
            if status == "1":
                is_bought = True
            elif status == "0":
                is_bought = False
            else:
                status_is_valid = False

            if (item_id is None or title == "" or price is None
                    or quantity is None or category_id is None
                    or not status_is_valid):
                skipped += 1
                continue
            if item_id in seen_ids:
                skipped += 1
                continue
            seen_ids[item_id] = True
            items.append(PurchaseItem(item_id, title, price, quantity,
                                      category_id, is_bought))
    return items, skipped


def save_categories(categories, path):
    """Записывает список категорий в файл (перезаписывая его)."""
    with open(path, "w", encoding="utf-8") as file:
        for category in categories:
            file.write(category.to_line() + "\n")


def save_items(items, path):
    """Записывает список товаров в файл (перезаписывая его)."""
    with open(path, "w", encoding="utf-8") as file:
        for item in items:
            file.write(item.to_line() + "\n")


def load_budget(path):
    """Загружает лимит бюджета из файла settings.txt.

    Формат строки: budget;значение. При отсутствии файла, некорректной
    строке или нулевом значении возвращает 0.0 (лимит не установлен).
    """
    if not os.path.exists(path):
        return 0.0
    with open(path, "r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if line == "":
                continue
            parts = line.split(SEPARATOR)
            if len(parts) != 2:
                continue
            if parts[0].strip() != "budget":
                continue
            value = parse_price(parts[1])
            if value is not None:
                return value
    return 0.0


def save_budget(budget, path):
    """Записывает лимит бюджета в файл settings.txt."""
    with open(path, "w", encoding="utf-8") as file:
        file.write("budget;{}\n".format(format_money(budget)))


def save_report(lines, path):
    """Записывает подготовленные строки отчёта в текстовый файл."""
    with open(path, "w", encoding="utf-8") as file:
        for line in lines:
            file.write(str(line) + "\n")
