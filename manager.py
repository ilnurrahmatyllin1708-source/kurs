"""
Модуль бизнес-логики приложения «Список покупок».

Содержит класс ShoppingManager, который хранит списки категорий и товаров
в памяти и выполняет все операции над ними: поиск, добавление, изменение,
удаление, фильтрацию и подсчёт сумм. Модуль ничего не знает о файлах
и о консольном меню, поэтому может использоваться независимо от них.
"""

from models import Category, PurchaseItem


class ShoppingManager:
    """Менеджер категорий и списка покупок.

    Атрибуты:
        categories (list)        - список объектов Category;
        items (list)             - список объектов PurchaseItem;
        last_category_id (int)   - наибольший выданный id категории;
        last_item_id (int)       - наибольший выданный id товара.

    Счётчики last_category_id и last_item_id нужны, чтобы идентификаторы
    не повторялись после удаления записей.
    """

    def __init__(self, categories=None, items=None, budget=0.0):
        """Создаёт менеджер с пустыми или переданными списками и бюджетом."""
        if categories is None:
            self.categories = []
        else:
            self.categories = list(categories)
        if items is None:
            self.items = []
        else:
            self.items = list(items)
        if budget is None or budget <= 0:
            self.budget = 0.0
        else:
            self.budget = round(float(budget), 2)

        self.last_category_id = 0
        self.last_item_id = 0
        for category in self.categories:
            if category.category_id > self.last_category_id:
                self.last_category_id = category.category_id
        for item in self.items:
            if item.item_id > self.last_item_id:
                self.last_item_id = item.item_id

    # ------------------------------------------------------------------
    # Служебные методы
    # ------------------------------------------------------------------

    def next_category_id(self):
        """Возвращает следующий свободный идентификатор категории."""
        return self.last_category_id + 1

    def next_item_id(self):
        """Возвращает следующий свободный идентификатор товара."""
        return self.last_item_id + 1

    # ------------------------------------------------------------------
    # Работа с категориями
    # ------------------------------------------------------------------

    def add_category(self, name):
        """Добавляет категорию с уникальным названием.

        Возвращает созданный объект Category или None, если название
        пустое, содержит ';' или уже занято (без учёта регистра).
        """
        name = str(name).strip()
        if name == "" or ";" in name:
            return None
        for category in self.categories:
            if category.name.lower() == name.lower():
                return None
        category_id = self.next_category_id()
        category = Category(category_id, name)
        self.categories.append(category)
        self.last_category_id = category_id
        return category

    def find_category(self, category_id):
        """Находит категорию по идентификатору или возвращает None."""
        for category in self.categories:
            if category.category_id == category_id:
                return category
        return None

    def category_name(self, category_id):
        """Возвращает название категории или строку «без категории»."""
        category = self.find_category(category_id)
        if category is None:
            return "без категории"
        return category.name

    def count_items_in_category(self, category_id):
        """Возвращает число товаров, привязанных к категории."""
        count = 0
        for item in self.items:
            if item.category_id == category_id:
                count += 1
        return count

    def delete_category(self, category_id, with_items=False):
        """Удаляет категорию по идентификатору.

        Если в категории есть товары, они удаляются только при
        with_items=True. Возвращает True при успешном удалении.
        """
        category = self.find_category(category_id)
        if category is None:
            return False
        has_items = self.count_items_in_category(category_id) > 0
        if has_items and not with_items:
            return False
        if with_items:
            remaining = []
            for item in self.items:
                if item.category_id != category_id:
                    remaining.append(item)
            self.items = remaining
        self.categories.remove(category)
        return True

    # ------------------------------------------------------------------
    # Работа с товарами
    # ------------------------------------------------------------------

    def add_item(self, title, price, quantity, category_id):
        """Добавляет товар в список покупок.

        Возвращает созданный объект PurchaseItem или None, если данные
        некорректны либо указанная категория не существует.
        """
        title = str(title).strip()
        if title == "" or ";" in title:
            return None
        if price <= 0 or quantity <= 0:
            return None
        if self.find_category(category_id) is None:
            return None
        item_id = self.next_item_id()
        item = PurchaseItem(item_id, title, price, quantity, category_id,
                            False)
        self.items.append(item)
        self.last_item_id = item_id
        return item

    def find_item(self, item_id):
        """Находит товар по идентификатору или возвращает None."""
        for item in self.items:
            if item.item_id == item_id:
                return item
        return None

    def update_item(self, item_id, title, price, quantity, category_id):
        """Изменяет поля товара с указанным идентификатором.

        Возвращает True, если товар найден и данные корректны.
        """
        item = self.find_item(item_id)
        if item is None:
            return False
        title = str(title).strip()
        if title == "" or ";" in title:
            return False
        if price <= 0 or quantity <= 0:
            return False
        if self.find_category(category_id) is None:
            return False
        item.title = title
        item.price = float(price)
        item.quantity = int(quantity)
        item.category_id = int(category_id)
        return True

    def toggle_item_status(self, item_id):
        """Переключает статус «куплено / не куплено» у товара."""
        item = self.find_item(item_id)
        if item is None:
            return False
        item.toggle_status()
        return True

    def delete_item(self, item_id):
        """Удаляет товар по идентификатору."""
        item = self.find_item(item_id)
        if item is None:
            return False
        self.items.remove(item)
        return True

    def get_items(self, category_id=None, only_unbought=False):
        """Возвращает список товаров с учётом фильтров.

        category_id   - если задан, выбираются товары только этой категории;
        only_unbought - если True, выбираются только некупленные товары.
        """
        result = []
        for item in self.items:
            if category_id is not None and item.category_id != category_id:
                continue
            if only_unbought and item.is_bought:
                continue
            result.append(item)
        return result

    # ------------------------------------------------------------------
    # Поиск, сортировка и дополнительные отчёты
    # ------------------------------------------------------------------

    def search_items(self, query):
        """Возвращает товары, в название которых входит подстрока query.

        Регистр букв не учитывается. Пустой запрос даёт пустой список.
        """
        text = str(query).strip().lower()
        if text == "":
            return []
        result = []
        for item in self.items:
            if text in item.title.lower():
                result.append(item)
        return result

    def item_sort_value(self, item, field):
        """Возвращает значение товара для сравнения при сортировке."""
        if field == "title":
            return item.title.lower()
        if field == "price":
            return item.price
        if field == "total":
            return item.total()
        if field == "category":
            return self.category_name(item.category_id).lower()
        if field == "status":
            if item.is_bought:
                return 1
            return 0
        return item.item_id

    def compare_items(self, first, second, field, reverse=False):
        """Сравнивает два товара по полю field.

        Возвращает -1, 0 или 1; при reverse=True порядок меняется
        на противоположный.
        """
        first_value = self.item_sort_value(first, field)
        second_value = self.item_sort_value(second, field)
        if first_value == second_value:
            return 0
        if first_value < second_value:
            result = -1
        else:
            result = 1
        if reverse:
            result = -result
        return result

    def sort_items(self, items, field, reverse=False):
        """Сортирует копию списка товаров сортировкой вставками.

        Параметры:
            items   - исходный список товаров;
            field   - поле: title, price, total, category или status;
            reverse - True для сортировки по убыванию.
        Исходный список не изменяется.
        """
        result = list(items)
        for index in range(1, len(result)):
            current = result[index]
            position = index - 1
            while (position >= 0 and
                   self.compare_items(result[position], current, field,
                                      reverse) > 0):
                result[position + 1] = result[position]
                position -= 1
            result[position + 1] = current
        return result

    def category_summary(self):
        """Возвращает сводку по категориям в виде списка словарей.

        Каждый словарь содержит ключи: category_id, name, count, bought,
        remaining, total. Товары без существующей категории попадают
        в строку «без категории».
        """
        stats = {}
        for category in self.categories:
            stats[category.category_id] = {
                "category_id": category.category_id,
                "name": category.name,
                "count": 0,
                "bought": 0.0,
                "remaining": 0.0,
                "total": 0.0,
            }
        for item in self.items:
            key = item.category_id
            if key not in stats:
                if 0 not in stats:
                    stats[0] = {
                        "category_id": 0,
                        "name": "без категории",
                        "count": 0,
                        "bought": 0.0,
                        "remaining": 0.0,
                        "total": 0.0,
                    }
                key = 0
            row = stats[key]
            row["count"] += 1
            row["total"] = round(row["total"] + item.total(), 2)
            if item.is_bought:
                row["bought"] = round(row["bought"] + item.total(), 2)
            else:
                row["remaining"] = round(row["remaining"] + item.total(), 2)
        result = []
        for key in stats:
            result.append(stats[key])
        return result

    def statistics(self):
        """Возвращает словарь со статистикой списка покупок."""
        bought_count = 0
        total = 0.0
        max_item = None
        for item in self.items:
            if item.is_bought:
                bought_count += 1
            total = round(total + item.total(), 2)
            if max_item is None or item.total() > max_item.total():
                max_item = item
        total_count = len(self.items)
        if total_count > 0:
            average = round(total / total_count, 2)
        else:
            average = 0.0
        top_name = None
        top_sum = 0.0
        for row in self.category_summary():
            if row["total"] > top_sum:
                top_sum = row["total"]
                top_name = row["name"]
        if max_item is None:
            max_title = None
            max_total = 0.0
        else:
            max_title = max_item.title
            max_total = max_item.total()
        return {
            "total_count": total_count,
            "bought_count": bought_count,
            "unbought_count": total_count - bought_count,
            "total_sum": total,
            "average": average,
            "max_item_title": max_title,
            "max_item_total": max_total,
            "top_category": top_name,
            "top_category_sum": top_sum,
        }

    def clear_bought(self):
        """Удаляет все купленные товары и возвращает их количество."""
        remaining = []
        removed = 0
        for item in self.items:
            if item.is_bought:
                removed += 1
            else:
                remaining.append(item)
        self.items = remaining
        return removed

    # ------------------------------------------------------------------
    # Бюджет
    # ------------------------------------------------------------------

    def set_budget(self, value):
        """Устанавливает положительный лимит бюджета."""
        if value <= 0:
            return False
        self.budget = round(float(value), 2)
        return True

    def clear_budget(self):
        """Сбрасывает лимит бюджета."""
        self.budget = 0.0

    def budget_balance(self):
        """Возвращает остаток бюджета по плану (может быть отрицательным)."""
        if self.budget <= 0:
            return 0.0
        return round(self.budget - self.total_sum(), 2)

    # ------------------------------------------------------------------
    # Подсчёт сумм
    # ------------------------------------------------------------------

    def total_sum(self, items=None):
        """Возвращает сумму стоимостей переданных или всех товаров."""
        if items is None:
            source = self.items
        else:
            source = items
        total = 0.0
        for item in source:
            total += item.total()
        return round(total, 2)

    def bought_sum(self):
        """Возвращает сумму стоимостей купленных товаров."""
        total = 0.0
        for item in self.items:
            if item.is_bought:
                total += item.total()
        return round(total, 2)

    def remaining_sum(self):
        """Возвращает сумму стоимостей ещё не купленных товаров."""
        total = 0.0
        for item in self.items:
            if not item.is_bought:
                total += item.total()
        return round(total, 2)

    def category_sum(self, category_id):
        """Возвращает сумму стоимостей товаров указанной категории."""
        total = 0.0
        for item in self.items:
            if item.category_id == category_id:
                total += item.total()
        return round(total, 2)
