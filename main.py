"""
Главный модуль консольного приложения «Список покупок».

Отвечает за взаимодействие с пользователем: главное меню, подменю
категорий, товаров, отчётов, поиска и сортировки, бюджета и статистики,
проверку корректности ввода, вывод таблиц. Бизнес-логика находится
в manager.py, работа с файлами - в storage.py.
"""

import os

from models import format_money, SEPARATOR
from manager import ShoppingManager
from storage import (load_categories, load_items, save_categories,
                     save_items, load_budget, save_budget, save_report,
                     parse_price, parse_int)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES_PATH = os.path.join(BASE_DIR, "categories.txt")
ITEMS_PATH = os.path.join(BASE_DIR, "purchases.txt")
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.txt")
REPORT_PATH = os.path.join(BASE_DIR, "report.txt")


# ----------------------------------------------------------------------
# Вспомогательные функции ввода
# ----------------------------------------------------------------------

def ask_name(prompt):
    """Запрашивает непустое название без символа ';'."""
    while True:
        text = input(prompt).strip()
        if text == "":
            print("Ошибка: название не может быть пустым. Повторите ввод.")
        elif SEPARATOR in text:
            print("Ошибка: название не должно содержать ';'. Повторите ввод.")
        else:
            return text


def ask_id(prompt):
    """Запрашивает целое положительное число (идентификатор)."""
    while True:
        text = input(prompt).strip()
        value = parse_int(text)
        if value is not None:
            return value
        print("Ошибка: введите целое положительное число. Повторите ввод.")


def ask_price(prompt):
    """Запрашивает положительную цену (точка или запятая)."""
    while True:
        text = input(prompt).strip().replace(",", ".")
        value = parse_price(text)
        if value is not None:
            return value
        print("Ошибка: сумма должна быть положительным числом "
              "(например, 89.90). Повторите ввод.")


def ask_quantity(prompt):
    """Запрашивает целое положительное количество."""
    while True:
        text = input(prompt).strip()
        value = parse_int(text)
        if value is not None:
            return value
        print("Ошибка: количество должно быть целым положительным "
              "числом. Повторите ввод.")


def ask_search_query():
    """Запрашивает непустую строку поиска без символа ';'."""
    while True:
        text = input("Введите часть названия товара: ").strip()
        if text == "":
            print("Ошибка: строка поиска не может быть пустой. "
                  "Повторите ввод.")
        elif SEPARATOR in text:
            print("Ошибка: строка поиска не должна содержать ';'. "
                  "Повторите ввод.")
        else:
            return text


def ask_existing_category(manager, prompt):
    """Запрашивает ID категории, которая есть в справочнике."""
    while True:
        category_id = ask_id(prompt)
        if manager.find_category(category_id) is not None:
            return category_id
        print("Ошибка: категория с ID {} не найдена. "
              "Повторите ввод.".format(category_id))


def ask_existing_item(manager, prompt):
    """Запрашивает ID товара, который есть в списке покупок."""
    while True:
        item_id = ask_id(prompt)
        if manager.find_item(item_id) is not None:
            return item_id
        print("Ошибка: товар с ID {} не найден. "
              "Повторите ввод.".format(item_id))


def ask_confirmation(question):
    """Задаёт вопрос «да/нет» и возвращает True при ответе «да» или «д»."""
    answer = input(question).strip().lower()
    if answer == "да" or answer == "д":
        return True
    return False


def save_all(manager):
    """Сохраняет категории, товары и настройки бюджета в файлы."""
    save_categories(manager.categories, CATEGORIES_PATH)
    save_items(manager.items, ITEMS_PATH)
    save_budget(manager.budget, SETTINGS_PATH)


# ----------------------------------------------------------------------
# Формирование таблиц и отчётов
# ----------------------------------------------------------------------

def build_row(values, widths, aligns):
    """Формирует одну строку таблицы с выравниванием столбцов."""
    cells = []
    for index in range(len(values)):
        if aligns[index] == "right":
            cells.append(values[index].rjust(widths[index]))
        else:
            cells.append(values[index].ljust(widths[index]))
    return " | ".join(cells)


def calc_widths(headers, rows):
    """Возвращает список ширин столбцов по максимальной длине значений."""
    widths = []
    for index in range(len(headers)):
        width = len(headers[index])
        for row in rows:
            if len(row[index]) > width:
                width = len(row[index])
        widths.append(width)
    return widths


def make_separator(widths):
    """Строит разделительную линию таблицы по ширинам столбцов."""
    parts = []
    for width in widths:
        parts.append("-" * width)
    return "-+-".join(parts)


def build_items_table_lines(items, manager):
    """Возвращает строки таблицы товаров в виде списка строк."""
    if len(items) == 0:
        return ["Список покупок пуст."]

    headers = ["ID", "Название", "Цена", "Кол-во", "Стоимость",
               "Категория", "Статус"]
    aligns = ["right", "left", "right", "right", "right", "left", "left"]

    rows = []
    for item in items:
        rows.append([
            str(item.item_id),
            item.title,
            format_money(item.price),
            str(item.quantity),
            format_money(item.total()),
            manager.category_name(item.category_id),
            item.status_text(),
        ])

    widths = calc_widths(headers, rows)
    separator = make_separator(widths)
    lines = [build_row(headers, widths, aligns), separator]
    for row in rows:
        lines.append(build_row(row, widths, aligns))
    lines.append(separator)
    lines.append("Позиций: {}, общая сумма: {}".format(
        len(items), format_money(manager.total_sum(items))))
    return lines


def print_table(items, manager):
    """Выводит список товаров в виде ровной текстовой таблицы."""
    lines = build_items_table_lines(items, manager)
    for line in lines:
        print(line)


def build_category_summary_lines(manager):
    """Возвращает строки сводного отчёта по категориям."""
    rows = manager.category_summary()
    if len(rows) == 0:
        return ["Категорий пока нет."]

    headers = ["Категория", "Товаров", "Куплено", "Осталось",
               "Всего", "Доля, %"]
    aligns = ["left", "right", "right", "right", "right", "right"]
    grand_total = manager.total_sum()
    total_count = 0
    table_rows = []
    for row in rows:
        total_count += row["count"]
        if grand_total > 0:
            share = round(row["total"] / grand_total * 100.0, 2)
        else:
            share = 0.0
        table_rows.append([
            row["name"],
            str(row["count"]),
            format_money(row["bought"]),
            format_money(row["remaining"]),
            format_money(row["total"]),
            "{:.2f}".format(share),
        ])
    if grand_total > 0:
        total_share = "100.00"
    else:
        total_share = "0.00"
    table_rows.append([
        "ИТОГО",
        str(total_count),
        format_money(manager.bought_sum()),
        format_money(manager.remaining_sum()),
        format_money(grand_total),
        total_share,
    ])

    widths = calc_widths(headers, table_rows)
    separator = make_separator(widths)
    lines = [build_row(headers, widths, aligns), separator]
    for row in table_rows:
        lines.append(build_row(row, widths, aligns))
    lines.append(separator)
    return lines


def format_budget_lines(manager):
    """Возвращает строки с состоянием бюджета."""
    if manager.budget <= 0:
        return ["Лимит бюджета не установлен."]
    lines = [
        "Лимит бюджета: {}".format(format_money(manager.budget)),
        "Планируемая сумма: {}".format(format_money(manager.total_sum())),
        "Куплено по факту: {}".format(format_money(manager.bought_sum())),
    ]
    balance = manager.budget_balance()
    if balance >= 0:
        lines.append("Остаток бюджета по плану: {}".format(
            format_money(balance)))
    else:
        lines.append("Превышение бюджета: {}".format(
            format_money(-balance)))
    return lines


def build_statistics_lines(manager):
    """Возвращает строки статистики списка покупок."""
    stats = manager.statistics()
    lines = [
        "--- СТАТИСТИКА СПИСКА ---",
        "Всего позиций: {} (куплено: {}, не куплено: {})".format(
            stats["total_count"], stats["bought_count"],
            stats["unbought_count"]),
        "Общая сумма: {}".format(format_money(stats["total_sum"])),
        "Средняя стоимость позиции: {}".format(
            format_money(stats["average"])),
    ]
    if stats["max_item_title"] is None:
        lines.append("Самый дорогой товар: нет данных")
    else:
        lines.append("Самый дорогой товар: «{}» — {}".format(
            stats["max_item_title"], format_money(stats["max_item_total"])))
    if stats["top_category"] is None:
        lines.append("Самая крупная категория: нет данных")
    else:
        lines.append("Самая крупная категория: «{}» — {}".format(
            stats["top_category"], format_money(stats["top_category_sum"])))
    return lines


def build_report_lines(manager):
    """Формирует полный текст отчёта для файла report.txt."""
    lines = []
    lines.append("ОТЧЁТ ПО СПИСКУ ПОКУПОК")
    lines.append("=" * 40)
    lines.append("Общая сумма: {}".format(
        format_money(manager.total_sum())))
    lines.append("Куплено: {}".format(format_money(manager.bought_sum())))
    lines.append("Осталось: {}".format(
        format_money(manager.remaining_sum())))
    budget_lines = format_budget_lines(manager)
    for line in budget_lines:
        lines.append(line)
    stats = manager.statistics()
    lines.append("Позиций: {}, куплено: {}, не куплено: {}".format(
        stats["total_count"], stats["bought_count"],
        stats["unbought_count"]))
    lines.append("")
    lines.append("СВОДКА ПО КАТЕГОРИЯМ")
    summary_lines = build_category_summary_lines(manager)
    for line in summary_lines:
        lines.append(line)
    lines.append("")
    lines.append("СПИСОК ПОКУПОК")
    table_lines = build_items_table_lines(manager.get_items(), manager)
    for line in table_lines:
        lines.append(line)
    return lines


def show_categories(manager):
    """Выводит список всех категорий."""
    if len(manager.categories) == 0:
        print("Категорий пока нет.")
        return
    for category in manager.categories:
        count = manager.count_items_in_category(category.category_id)
        print("{} (товаров: {})".format(category, count))


# ----------------------------------------------------------------------
# Подменю категорий
# ----------------------------------------------------------------------

def add_category_dialog(manager):
    """Диалог добавления категории."""
    name = ask_name("Введите название категории: ")
    category = manager.add_category(name)
    if category is None:
        print("Ошибка: категория с таким названием уже существует.")
    else:
        save_all(manager)
        print("Категория добавлена: {}".format(category))


def delete_category_dialog(manager):
    """Диалог удаления категории с подтверждением при наличии товаров."""
    if len(manager.categories) == 0:
        print("Категорий пока нет.")
        return
    show_categories(manager)
    category_id = ask_existing_category(
        manager, "Введите ID категории для удаления: ")
    category = manager.find_category(category_id)
    count = manager.count_items_in_category(category_id)
    if count > 0:
        question = ("В категории «{}» есть товаров: {}. "
                    "Удалить категорию вместе с товарами? (да/нет): ".format(
                        category.name, count))
        if ask_confirmation(question):
            manager.delete_category(category_id, True)
            save_all(manager)
            print("Категория и её товары удалены.")
        else:
            print("Удаление отменено.")
    else:
        manager.delete_category(category_id)
        save_all(manager)
        print("Категория удалена.")


def categories_menu(manager):
    """Цикл подменю управления категориями."""
    while True:
        print()
        print("--- КАТЕГОРИИ ---")
        print("1. Добавить категорию")
        print("2. Показать все категории")
        print("3. Удалить категорию")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            add_category_dialog(manager)
        elif choice == "2":
            show_categories(manager)
        elif choice == "3":
            delete_category_dialog(manager)
        elif choice == "0":
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


# ----------------------------------------------------------------------
# Подменю товаров
# ----------------------------------------------------------------------

def add_item_dialog(manager):
    """Диалог добавления товара."""
    if len(manager.categories) == 0:
        print("Сначала добавьте хотя бы одну категорию "
              "(меню «Категории»).")
        return
    print("Доступные категории:")
    show_categories(manager)
    category_id = ask_existing_category(
        manager, "Введите ID категории для товара: ")
    title = ask_name("Введите название товара: ")
    price = ask_price("Введите цену за единицу: ")
    quantity = ask_quantity("Введите количество: ")
    item = manager.add_item(title, price, quantity, category_id)
    if item is None:
        print("Ошибка: не удалось добавить товар.")
    else:
        save_all(manager)
        print("Товар добавлен: {}".format(item))


def edit_item_dialog(manager):
    """Диалог редактирования товара (пустой ввод оставляет поле)."""
    if len(manager.items) == 0:
        print("Список покупок пуст.")
        return
    print_table(manager.get_items(), manager)
    item_id = ask_existing_item(
        manager, "Введите ID товара для редактирования: ")
    item = manager.find_item(item_id)
    print("Текущие данные: {}".format(item))
    print("Пустой ввод оставляет поле без изменений.")

    title = item.title
    while True:
        text = input("Новое название (Enter — оставить «{}»): ".format(
            item.title)).strip()
        if text == "":
            break
        if SEPARATOR in text:
            print("Ошибка: название не должно содержать ';'. "
                  "Повторите ввод.")
            continue
        title = text
        break

    price = item.price
    while True:
        text = input("Новая цена (Enter — оставить {}): ".format(
            format_money(item.price))).strip()
        if text == "":
            break
        value = parse_price(text.replace(",", "."))
        if value is None:
            print("Ошибка: цена должна быть положительным числом. "
                  "Повторите ввод.")
            continue
        price = value
        break

    quantity = item.quantity
    while True:
        text = input("Новое количество (Enter — оставить {}): ".format(
            item.quantity)).strip()
        if text == "":
            break
        value = parse_int(text)
        if value is None:
            print("Ошибка: количество должно быть целым положительным "
                  "числом. Повторите ввод.")
            continue
        quantity = value
        break

    category_id = item.category_id
    category_is_valid = manager.find_category(item.category_id) is not None
    print("Доступные категории:")
    show_categories(manager)
    while True:
        text = input("Новый ID категории (Enter — оставить {}): ".format(
            item.category_id)).strip()
        if text == "":
            if category_is_valid:
                break
            print("Ошибка: текущая категория отсутствует, введите ID "
                  "существующей категории. Повторите ввод.")
            continue
        value = parse_int(text)
        if value is None:
            print("Ошибка: введите целое положительное число. "
                  "Повторите ввод.")
            continue
        if manager.find_category(value) is None:
            print("Ошибка: категория с ID {} не найдена. "
                  "Повторите ввод.".format(value))
            continue
        category_id = value
        break

    if manager.update_item(item_id, title, price, quantity, category_id):
        save_all(manager)
        print("Товар изменён: {}".format(manager.find_item(item_id)))
    else:
        print("Ошибка: не удалось изменить товар.")


def toggle_item_dialog(manager):
    """Диалог переключения статуса «куплено / не куплено»."""
    if len(manager.items) == 0:
        print("Список покупок пуст.")
        return
    print_table(manager.get_items(), manager)
    item_id = ask_existing_item(
        manager, "Введите ID товара для смены статуса: ")
    manager.toggle_item_status(item_id)
    save_all(manager)
    item = manager.find_item(item_id)
    print("Статус товара «{}» изменён на «{}».".format(
        item.title, item.status_text()))


def delete_item_dialog(manager):
    """Диалог удаления товара."""
    if len(manager.items) == 0:
        print("Список покупок пуст.")
        return
    print_table(manager.get_items(), manager)
    item_id = ask_existing_item(manager, "Введите ID товара для удаления: ")
    item = manager.find_item(item_id)
    title = item.title
    manager.delete_item(item_id)
    save_all(manager)
    print("Товар «{}» удалён.".format(title))


def clear_bought_dialog(manager):
    """Диалог удаления всех купленных товаров с подтверждением."""
    if len(manager.items) == 0:
        print("Список покупок пуст.")
        return
    stats = manager.statistics()
    bought_count = stats["bought_count"]
    if bought_count == 0:
        print("Нет купленных товаров.")
        return
    question = ("Удалить все купленные товары ({} шт.)? (да/нет): ".format(
        bought_count))
    if ask_confirmation(question):
        removed = manager.clear_bought()
        save_all(manager)
        print("Удалено купленных позиций: {}.".format(removed))
    else:
        print("Удаление отменено.")


def items_menu(manager):
    """Цикл подменю управления товарами."""
    while True:
        print()
        print("--- ТОВАРЫ ---")
        print("1. Добавить товар")
        print("2. Показать все товары")
        print("3. Редактировать товар")
        print("4. Отметить «куплено / не куплено»")
        print("5. Удалить товар")
        print("6. Очистить купленное")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            add_item_dialog(manager)
        elif choice == "2":
            print_table(manager.get_items(), manager)
        elif choice == "3":
            edit_item_dialog(manager)
        elif choice == "4":
            toggle_item_dialog(manager)
        elif choice == "5":
            delete_item_dialog(manager)
        elif choice == "6":
            clear_bought_dialog(manager)
        elif choice == "0":
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


# ----------------------------------------------------------------------
# Подменю отчётов и фильтрации
# ----------------------------------------------------------------------

def category_sum_dialog(manager):
    """Показывает сумму расходов по выбранной категории."""
    if len(manager.categories) == 0:
        print("Категорий пока нет.")
        return
    show_categories(manager)
    category_id = ask_existing_category(
        manager, "Введите ID категории: ")
    category = manager.find_category(category_id)
    count = manager.count_items_in_category(category_id)
    if count == 0:
        print("В категории «{}» нет товаров. Сумма: 0.00".format(
            category.name))
    else:
        print("Сумма по категории «{}»: {}".format(
            category.name, format_money(manager.category_sum(category_id))))


def category_items_dialog(manager):
    """Показывает товары только выбранной категории."""
    if len(manager.categories) == 0:
        print("Категорий пока нет.")
        return
    show_categories(manager)
    category_id = ask_existing_category(
        manager, "Введите ID категории: ")
    category = manager.find_category(category_id)
    items = manager.get_items(category_id)
    print("Товары категории «{}»:".format(category.name))
    print_table(items, manager)


def unbought_items_dialog(manager):
    """Показывает только некупленные товары."""
    items = manager.get_items(None, True)
    if len(items) == 0:
        print("Некупленных товаров нет.")
        return
    print("Некупленные товары:")
    print_table(items, manager)


def category_summary_dialog(manager):
    """Показывает сводный отчёт по категориям."""
    lines = build_category_summary_lines(manager)
    for line in lines:
        print(line)


def reports_menu(manager):
    """Цикл подменю подсчётов и фильтрации."""
    while True:
        print()
        print("--- ОТЧЁТЫ И ФИЛЬТРАЦИЯ ---")
        print("1. Общая сумма всех покупок")
        print("2. Сумма купленных товаров")
        print("3. Сумма оставшихся товаров")
        print("4. Сумма расходов по категории")
        print("5. Товары выбранной категории")
        print("6. Только некупленные товары")
        print("7. Сводный отчёт по категориям")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            print("Общая сумма всех покупок: {}".format(
                format_money(manager.total_sum())))
            if manager.budget > 0:
                balance = manager.budget_balance()
                if balance >= 0:
                    print("Остаток бюджета: {}".format(
                        format_money(balance)))
                else:
                    print("Превышение бюджета: {}".format(
                        format_money(-balance)))
        elif choice == "2":
            print("Сумма купленных товаров: {}".format(
                format_money(manager.bought_sum())))
        elif choice == "3":
            print("Сумма оставшихся товаров: {}".format(
                format_money(manager.remaining_sum())))
        elif choice == "4":
            category_sum_dialog(manager)
        elif choice == "5":
            category_items_dialog(manager)
        elif choice == "6":
            unbought_items_dialog(manager)
        elif choice == "7":
            category_summary_dialog(manager)
        elif choice == "0":
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


# ----------------------------------------------------------------------
# Подменю поиска и сортировки
# ----------------------------------------------------------------------

def search_items_dialog(manager):
    """Поиск товаров по части названия без учёта регистра."""
    if len(manager.items) == 0:
        print("Список покупок пуст.")
        return
    query = ask_search_query()
    found = manager.search_items(query)
    if len(found) == 0:
        print("Товары не найдены.")
    else:
        print("Найдено позиций: {}".format(len(found)))
        print_table(found, manager)


def show_sorted_items(manager, field, reverse, title):
    """Показывает отсортированный список товаров."""
    if len(manager.items) == 0:
        print("Список покупок пуст.")
        return
    sorted_items = manager.sort_items(manager.items, field, reverse)
    print(title)
    print_table(sorted_items, manager)


def search_sort_menu(manager):
    """Цикл подменю поиска и сортировки."""
    while True:
        print()
        print("--- ПОИСК И СОРТИРОВКА ---")
        print("1. Поиск товаров по части названия")
        print("2. Сортировка по названию (А–Я)")
        print("3. Сортировка по цене (по возрастанию)")
        print("4. Сортировка по стоимости (по убыванию)")
        print("5. Сортировка по категории (А–Я)")
        print("6. Сортировка по статусу (сначала некупленные)")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            search_items_dialog(manager)
        elif choice == "2":
            show_sorted_items(manager, "title", False,
                              "Сортировка по названию (А–Я):")
        elif choice == "3":
            show_sorted_items(manager, "price", False,
                              "Сортировка по цене (по возрастанию):")
        elif choice == "4":
            show_sorted_items(manager, "total", True,
                              "Сортировка по стоимости (по убыванию):")
        elif choice == "5":
            show_sorted_items(manager, "category", False,
                              "Сортировка по категории (А–Я):")
        elif choice == "6":
            show_sorted_items(manager, "status", False,
                              "Сортировка по статусу "
                              "(сначала некупленные):")
        elif choice == "0":
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


# ----------------------------------------------------------------------
# Подменю бюджета и статистики
# ----------------------------------------------------------------------

def set_budget_dialog(manager):
    """Диалог установки лимита бюджета."""
    if manager.budget > 0:
        print("Текущий лимит бюджета: {}".format(
            format_money(manager.budget)))
    else:
        print("Лимит бюджета не установлен.")
    value = ask_price("Введите новый лимит бюджета: ")
    manager.set_budget(value)
    save_all(manager)
    print("Лимит бюджета установлен: {}".format(format_money(manager.budget)))


def reset_budget_dialog(manager):
    """Диалог сброса лимита бюджета."""
    if manager.budget <= 0:
        print("Лимит бюджета не установлен.")
        return
    question = "Сбросить лимит бюджета {}? (да/нет): ".format(
        format_money(manager.budget))
    if ask_confirmation(question):
        manager.clear_budget()
        save_all(manager)
        print("Лимит бюджета сброшен.")
    else:
        print("Действие отменено.")


def show_budget_dialog(manager):
    """Показывает состояние бюджета."""
    lines = format_budget_lines(manager)
    for line in lines:
        print(line)


def show_statistics_dialog(manager):
    """Показывает статистику списка покупок."""
    lines = build_statistics_lines(manager)
    for line in lines:
        print(line)


def export_report_dialog(manager):
    """Сохраняет отчёт в файл report.txt."""
    lines = build_report_lines(manager)
    save_report(lines, REPORT_PATH)
    print("Отчёт сохранён в файл: {}".format(REPORT_PATH))


def budget_stats_menu(manager):
    """Цикл подменю бюджета и статистики."""
    while True:
        print()
        print("--- БЮДЖЕТ И СТАТИСТИКА ---")
        print("1. Состояние бюджета")
        print("2. Установить лимит бюджета")
        print("3. Сбросить лимит бюджета")
        print("4. Статистика списка")
        print("5. Экспорт отчёта в report.txt")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            show_budget_dialog(manager)
        elif choice == "2":
            set_budget_dialog(manager)
        elif choice == "3":
            reset_budget_dialog(manager)
        elif choice == "4":
            show_statistics_dialog(manager)
        elif choice == "5":
            export_report_dialog(manager)
        elif choice == "0":
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


# ----------------------------------------------------------------------
# Главное меню и точка входа
# ----------------------------------------------------------------------

def main_menu(manager):
    """Цикл главного меню программы."""
    while True:
        print()
        print("===== СПИСОК ПОКУПОК =====")
        print("1. Категории")
        print("2. Товары")
        print("3. Отчёты и фильтрация")
        print("4. Поиск и сортировка")
        print("5. Бюджет и статистика")
        print("0. Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            categories_menu(manager)
        elif choice == "2":
            items_menu(manager)
        elif choice == "3":
            reports_menu(manager)
        elif choice == "4":
            search_sort_menu(manager)
        elif choice == "5":
            budget_stats_menu(manager)
        elif choice == "0":
            print("Работа программы завершена. До свидания!")
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


def main():
    """Загружает данные и запускает главное меню."""
    categories, skipped_categories = load_categories(CATEGORIES_PATH)
    items, skipped_items = load_items(ITEMS_PATH)
    budget = load_budget(SETTINGS_PATH)
    if skipped_categories > 0 or skipped_items > 0:
        print("При загрузке пропущено некорректных строк: "
              "categories.txt — {}, purchases.txt — {}.".format(
                  skipped_categories, skipped_items))
    manager = ShoppingManager(categories, items, budget)
    main_menu(manager)


if __name__ == "__main__":
    main()
