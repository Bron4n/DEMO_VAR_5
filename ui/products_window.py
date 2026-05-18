from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QIcon, QPixmap

from database.db import BASE_DIR
from services.product_service import (
    add_product,
    delete_product,
    get_categories,
    get_manufacturers,
    get_product,
    get_products,
    get_suppliers,
    update_product,
)
from ui.orders_window import OrdersWindow
from ui.product_form import ProductForm


# Главное окно со списком товаров.
class ProductsWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.categories = []
        self.manufacturers = []
        self.suppliers = []
        self.products = []
        self.orders_window = None

        self.setWindowTitle("Учет мебели")
        self.setWindowIcon(QIcon(str(BASE_DIR / "resources" / "Icon.ico")))
        self.resize(1200, 720)

        self.logo_label = QLabel()
        logo = QPixmap(str(BASE_DIR / "resources" / "picture.png"))
        if not logo.isNull():
            self.logo_label.setPixmap(
                logo.scaled(80, 50, Qt.AspectRatioMode.KeepAspectRatio)
            )

        self.title_label = QLabel("Товары на складе")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.user_label = QLabel(f"{user['full_name']} ({user['role']})")
        self.user_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по текстовым полям")

        self.supplier_filter = QComboBox()
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Без сортировки", None)
        self.sort_combo.addItem("Остаток по возрастанию", "quantity_asc")
        self.sort_combo.addItem("Остаток по убыванию", "quantity_desc")

        self.refresh_button = QPushButton("Обновить")
        self.add_button = QPushButton("Добавить товар")
        self.edit_button = QPushButton("Редактировать")
        self.delete_button = QPushButton("Удалить")
        self.orders_button = QPushButton("Заказы")
        self.logout_button = QPushButton("Выйти")

        top_layout = QHBoxLayout()
        top_layout.addWidget(self.logo_label)
        top_layout.addWidget(self.title_label)
        top_layout.addStretch()
        top_layout.addWidget(self.user_label)
        top_layout.addWidget(self.logout_button)

        self.search_label = QLabel("Поиск:")
        self.supplier_label = QLabel("Поставщик:")
        self.sort_label = QLabel("Сортировка:")

        filters_layout = QHBoxLayout()
        filters_layout.addWidget(self.search_label)
        filters_layout.addWidget(self.search_input, 1)
        filters_layout.addWidget(self.supplier_label)
        filters_layout.addWidget(self.supplier_filter)
        filters_layout.addWidget(self.sort_label)
        filters_layout.addWidget(self.sort_combo)
        filters_layout.addWidget(self.refresh_button)

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.orders_button)
        buttons_layout.addStretch()

        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels(
            [
                "Фото",
                "Название",
                "Категория",
                "Описание",
                "Производитель",
                "Поставщик",
                "Цена",
                "Ед.",
                "Кол-во",
                "Скидка",
                "ID",
            ]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnHidden(10, True)

        layout = QVBoxLayout()
        layout.addLayout(top_layout)
        layout.addLayout(filters_layout)
        layout.addLayout(buttons_layout)
        layout.addWidget(self.table)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        self.search_input.textChanged.connect(self.load_products)
        self.supplier_filter.currentIndexChanged.connect(self.load_products)
        self.sort_combo.currentIndexChanged.connect(self.load_products)
        self.refresh_button.clicked.connect(self.load_products)
        self.add_button.clicked.connect(self.add_product)
        self.edit_button.clicked.connect(self.edit_product)
        self.delete_button.clicked.connect(self.delete_product)
        self.orders_button.clicked.connect(self.show_orders)
        self.logout_button.clicked.connect(self.logout_requested.emit)
        self.table.doubleClicked.connect(self.edit_product)

        self.load_dictionaries()
        self._apply_role_rules()
        self.load_products()

    def load_dictionaries(self):
        # Справочники нужны для фильтра и формы товара.
        self.categories = get_categories()
        self.manufacturers = get_manufacturers()
        self.suppliers = get_suppliers()

        self.supplier_filter.blockSignals(True)
        self.supplier_filter.clear()
        self.supplier_filter.addItem("Все поставщики", None)
        for supplier in self.suppliers:
            self.supplier_filter.addItem(supplier["name"], supplier["id"])
        self.supplier_filter.blockSignals(False)

    def load_products(self):
        # Обновление таблицы с учетом роли пользователя.
        can_search = self.user["role"] in ("manager", "admin")
        search_text = self.search_input.text().strip() if can_search else ""
        supplier_id = self.supplier_filter.currentData() if can_search else None
        sort_order = self.sort_combo.currentData() if can_search else None
        self.products = get_products(search_text, supplier_id, sort_order)

        self.table.setRowCount(len(self.products))
        for row_index, product in enumerate(self.products):
            self.table.setRowHeight(row_index, 78)
            background = self._row_background(product)
            text_color = "#FFFFFF" if background == "#2E8B57" else "#111111"

            image_label = QLabel()
            image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            image_label.setStyleSheet(f"background: {background};")
            pixmap = self._product_pixmap(product["image_path"])
            image_label.setPixmap(pixmap)
            self.table.setCellWidget(row_index, 0, image_label)

            values = {
                1: product["name"],
                2: product["category"],
                3: product["description"] or "",
                4: product["manufacturer"] or "",
                5: product["supplier"],
                7: product["unit"] or "",
                8: product["quantity"],
                9: f"{product['discount']}%",
                10: product["id"],
            }
            for column_index, value in values.items():
                item = QTableWidgetItem(str(value))
                item.setBackground(QBrush(QColor(background)))
                item.setForeground(QBrush(QColor(text_color)))
                self.table.setItem(row_index, column_index, item)

            price_label = QLabel(self._price_text(product))
            price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            price_label.setStyleSheet(f"background: {background}; color: {text_color};")
            self.table.setCellWidget(row_index, 6, price_label)

    def add_product(self):
        # Добавлять товары может только администратор.
        if self.user["role"] != "admin":
            QMessageBox.warning(self, "Доступ запрещен", "Добавлять товары может только администратор.")
            return

        form = ProductForm(self.categories, self.suppliers, self.manufacturers, parent=self)
        if form.exec() == ProductForm.DialogCode.Accepted:
            add_product(form.get_data())
            self.load_dictionaries()
            self.load_products()

    def edit_product(self):
        # Редактировать товары может только администратор.
        if self.user["role"] != "admin":
            return

        product_id = self._selected_product_id()
        if product_id is None:
            QMessageBox.information(self, "Товар", "Выберите товар")
            return

        product = get_product(product_id)
        form = ProductForm(self.categories, self.suppliers, self.manufacturers, product, self)
        if form.exec() == ProductForm.DialogCode.Accepted:
            update_product(product_id, form.get_data())
            form.delete_old_image_if_needed()
            self.load_dictionaries()
            self.load_products()

    def delete_product(self):
        # Удаление товара с подтверждением.
        if self.user["role"] != "admin":
            QMessageBox.warning(self, "Доступ запрещен", "Удалять товары может только администратор.")
            return

        product_id = self._selected_product_id()
        if product_id is None:
            QMessageBox.information(self, "Товар", "Выберите товар")
            return

        answer = QMessageBox.question(
            self,
            "Удаление",
            "Удалить выбранный товар?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                delete_product(product_id)
                self.load_products()
            except Exception as error:
                QMessageBox.warning(
                    self,
                    "Ошибка удаления",
                    "Не удалось удалить товар.\n"
                    "Возможно, этот товар уже используется в заказе.\n"
                    f"Техническая информация: {error}",
                )

    def show_orders(self):
        # Заказы доступны менеджеру и администратору.
        if self.user["role"] not in ("manager", "admin"):
            QMessageBox.warning(self, "Доступ запрещен", "Заказы доступны менеджеру и администратору.")
            return

        if self.orders_window and self.orders_window.isVisible():
            self.orders_window.raise_()
            self.orders_window.activateWindow()
            return

        self.orders_window = OrdersWindow(self.user, self)
        self.orders_window.destroyed.connect(self._clear_orders_window)
        self.orders_window.show()

    def _selected_product_id(self):
        # ID хранится в скрытой колонке таблицы.
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return None
        row = selected_rows[0].row()
        return int(self.table.item(row, 10).text())

    def _apply_role_rules(self):
        # Скрываем элементы, которые недоступны роли.
        role = self.user["role"]
        can_search = role in ("manager", "admin")
        is_admin = role == "admin"

        filter_widgets = (
            self.search_label,
            self.search_input,
            self.supplier_label,
            self.supplier_filter,
            self.sort_label,
            self.sort_combo,
        )
        for widget in filter_widgets:
            widget.setEnabled(can_search)
            widget.setVisible(can_search)

        self.add_button.setVisible(is_admin)
        self.edit_button.setVisible(is_admin)
        self.delete_button.setVisible(is_admin)
        self.orders_button.setVisible(role in ("manager", "admin"))

    def _row_background(self, product):
        # Цвет строки зависит от остатка и скидки.
        if product["quantity"] == 0:
            return "#ADD8E6"
        if product["discount"] > 15:
            return "#2E8B57"
        return "#FFFFFF"

    def _product_pixmap(self, image_path):
        # Если фото нет, показываем заглушку.
        path = BASE_DIR / image_path if image_path else self._default_image_path()
        if not path.exists():
            path = self._default_image_path()

        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            pixmap = QPixmap(str(self._default_image_path()))
        return pixmap.scaled(
            90,
            60,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _price_text(self, product):
        # При скидке показываем старую и новую цену.
        if product["discount"] > 0:
            final_color = "#FFFFFF" if product["discount"] > 15 and product["quantity"] != 0 else "#111111"
            return (
                f"<span style='color:#CC0000; text-decoration:line-through;'>"
                f"{product['price']:.2f}</span><br>"
                f"<span style='color:{final_color};'>{product['final_price']:.2f}</span>"
            )
        return f"{product['price']:.2f}"

    def _clear_orders_window(self):
        # После закрытия заказов можно открыть окно заново.
        self.orders_window = None

    def _default_image_path(self):
        return BASE_DIR / "resources" / "picture.png"
