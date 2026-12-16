"""
Главный модуль консольного приложения «Список покупок».

Отвечает за взаимодействие с пользователем: главное меню, подменю
категорий, товаров и отчётов, проверку корректности ввода, вывод таблиц.
Бизнес-логика находится в manager.py, работа с файлами - в storage.py.
"""

import os

from models import format_money, SEPARATOR
from manager import ShoppingManager
from storage import (load_categories, load_items, save_categories,
                     save_items, parse_price, parse_int)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES_PATH = os.path.join(BASE_DIR, "categories.txt")
ITEMS_PATH = os.path.join(BASE_DIR, "purchases.txt")


# ----------------------------------------------------------------------
# Вспомогательные функции ввода и вывода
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
        print("Ошибка: цена должна быть положительным числом "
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


def save_all(manager):
    """Сохраняет категории и товары в файлы данных."""
    save_categories(manager.categories, CATEGORIES_PATH)
    save_items(manager.items, ITEMS_PATH)


def build_row(values, widths, aligns):
    """Формирует одну строку таблицы с выравниванием столбцов."""
    cells = []
    for index in range(len(values)):
        if aligns[index] == "right":
            cells.append(values[index].rjust(widths[index]))
        else:
            cells.append(values[index].ljust(widths[index]))
    return " | ".join(cells)


def print_table(items, manager):
    """Выводит список товаров в виде ровной текстовой таблицы."""
    if len(items) == 0:
        print("Список покупок пуст.")
        return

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

    widths = []
    for index in range(len(headers)):
        width = len(headers[index])
        for row in rows:
            if len(row[index]) > width:
                width = len(row[index])
        widths.append(width)

    separator_parts = []
    for width in widths:
        separator_parts.append("-" * width)
    separator = "-+-".join(separator_parts)

    print(build_row(headers, widths, aligns))
    print(separator)
    for row in rows:
        print(build_row(row, widths, aligns))
    print(separator)
    print("Позиций: {}, общая сумма: {}".format(
        len(items), format_money(manager.total_sum(items))))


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
        answer = input(question).strip().lower()
        if answer == "да" or answer == "д":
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
    print("Доступные категории:")
    show_categories(manager)
    while True:
        text = input("Новый ID категории (Enter — оставить {}): ".format(
            item.category_id)).strip()
        if text == "":
            break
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
        print("0. Назад")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            print("Общая сумма всех покупок: {}".format(
                format_money(manager.total_sum())))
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
        print("0. Выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            categories_menu(manager)
        elif choice == "2":
            items_menu(manager)
        elif choice == "3":
            reports_menu(manager)
        elif choice == "0":
            print("Работа программы завершена. До свидания!")
            return
        else:
            print("Неверный пункт меню. Повторите ввод.")


def main():
    """Загружает данные и запускает главное меню."""
    categories, skipped_categories = load_categories(CATEGORIES_PATH)
    items, skipped_items = load_items(ITEMS_PATH)
    if skipped_categories > 0 or skipped_items > 0:
        print("При загрузке пропущено некорректных строк: "
              "categories.txt — {}, purchases.txt — {}.".format(
                  skipped_categories, skipped_items))
    manager = ShoppingManager(categories, items)
    main_menu(manager)


if __name__ == "__main__":
    main()
