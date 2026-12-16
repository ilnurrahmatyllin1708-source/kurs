"""
Модуль моделей данных приложения «Список покупок».

Содержит два класса предметной области:
    Category      - категория товаров (например, «Молочные продукты»);
    PurchaseItem  - отдельная позиция списка покупок.

Модуль не выполняет ввод-вывод: он только хранит данные и умеет
преобразовывать объект в строку формата TXT-файла (метод to_line).
Чтение строк из файла и создание объектов выполняет модуль storage.py,
поэтому все значения, передаваемые в конструкторы, должны быть
проверены до создания объекта.

Формат строки категории:  id;название
Формат строки товара:     id;название;цена;количество;id_категории;статус
"""

SEPARATOR = ";"  # разделитель полей в текстовых файлах данных


def format_money(value):
    """Возвращает сумму в виде строки с двумя знаками после запятой."""
    return "{:.2f}".format(value)


class Category:
    """Категория товаров.

    Атрибуты:
        category_id (int) - уникальный идентификатор категории;
        name (str)        - название категории.
    """

    def __init__(self, category_id, name):
        """Создаёт категорию с заданным идентификатором и названием."""
        self.category_id = int(category_id)
        self.name = str(name).strip()

    def rename(self, new_name):
        """Изменяет название категории на new_name."""
        self.name = str(new_name).strip()

    def to_line(self):
        """Возвращает строку для файла categories.txt: id;название."""
        return SEPARATOR.join([str(self.category_id), self.name])

    def __str__(self):
        """Текстовое представление для вывода в консоль."""
        return "[{}] {}".format(self.category_id, self.name)


class PurchaseItem:
    """Позиция списка покупок.

    Атрибуты:
        item_id (int)     - уникальный идентификатор позиции;
        title (str)       - название товара;
        price (float)     - цена за одну единицу товара;
        quantity (int)    - количество единиц товара;
        category_id (int) - идентификатор категории, к которой относится товар;
        is_bought (bool)  - True, если товар уже куплен, иначе False.
    """

    def __init__(self, item_id, title, price, quantity, category_id,
                 is_bought=False):
        """Создаёт позицию списка покупок."""
        self.item_id = int(item_id)
        self.title = str(title).strip()
        self.price = float(price)
        self.quantity = int(quantity)
        self.category_id = int(category_id)
        self.is_bought = bool(is_bought)

    def total(self):
        """Возвращает стоимость позиции: цена, умноженная на количество."""
        return round(self.price * self.quantity, 2)

    def status_text(self):
        """Возвращает статус позиции в виде строки для пользователя."""
        if self.is_bought:
            return "куплено"
        return "не куплено"

    def mark_bought(self):
        """Отмечает позицию как купленную."""
        self.is_bought = True

    def mark_not_bought(self):
        """Снимает отметку «куплено» с позиции."""
        self.is_bought = False

    def toggle_status(self):
        """Переключает статус позиции на противоположный."""
        self.is_bought = not self.is_bought

    def to_line(self):
        """Возвращает строку для файла purchases.txt.

        Формат: id;название;цена;количество;id_категории;статус,
        где статус равен 1 для купленного товара и 0 для некупленного.
        """
        if self.is_bought:
            status = "1"
        else:
            status = "0"
        return SEPARATOR.join([
            str(self.item_id),
            self.title,
            format_money(self.price),
            str(self.quantity),
            str(self.category_id),
            status,
        ])

    def __str__(self):
        """Текстовое представление позиции для вывода в консоль."""
        return "[{}] {} - {} x {} = {} ({})".format(
            self.item_id,
            self.title,
            format_money(self.price),
            self.quantity,
            format_money(self.total()),
            self.status_text(),
        )
