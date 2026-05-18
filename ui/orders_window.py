from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from services.order_service import (
    add_order,
    delete_order,
    get_order,
    get_orders,
    get_users,
    update_order,
)


# Окно просмотра и редактирования заказов.
class OrdersWindow(QWidget):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.users = []

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle("Заказы")
        self.resize(620, 420)

        self.add_button = QPushButton("Добавить")
        self.edit_button = QPushButton("Редактировать")
        self.delete_button = QPushButton("Удалить")
        self.close_button = QPushButton("Назад")

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Клиент", "Дата", "Позиций"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setColumnHidden(0, True)

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.close_button)

        layout = QVBoxLayout(self)
        layout.addLayout(buttons_layout)
        layout.addWidget(self.table)

        self.add_button.clicked.connect(self.add_order)
        self.edit_button.clicked.connect(self.edit_order)
        self.delete_button.clicked.connect(self.delete_order)
        self.close_button.clicked.connect(self.close)
        self.table.doubleClicked.connect(self.edit_order)

        self.load_users()
        self.apply_role_rules()
        self.load_orders()

    def load_users(self):
        # Пользователи нужны для выбора клиента.
        self.users = get_users()

    def load_orders(self):
        # Заполнение таблицы заказов.
        orders = get_orders()
        self.table.setRowCount(len(orders))
        for row_index, order in enumerate(orders):
            values = [
                order["id"],
                order["full_name"],
                order["order_date"],
                order["items_count"] or 0,
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(str(value)))

    def add_order(self):
        # Добавлять заказы может только администратор.
        if self.user["role"] != "admin":
            return

        form = OrderForm(self.users, parent=self)
        if form.exec() == OrderForm.DialogCode.Accepted:
            data = form.get_data()
            add_order(data["user_id"], data["order_date"])
            self.load_orders()

    def edit_order(self):
        # Редактирование выбранного заказа.
        if self.user["role"] != "admin":
            return

        order_id = self.selected_order_id()
        if order_id is None:
            QMessageBox.information(self, "Заказ", "Выберите заказ для редактирования.")
            return

        form = OrderForm(self.users, get_order(order_id), self)
        if form.exec() == OrderForm.DialogCode.Accepted:
            data = form.get_data()
            update_order(order_id, data["user_id"], data["order_date"])
            self.load_orders()

    def delete_order(self):
        # Удаление заказа после предупреждения.
        if self.user["role"] != "admin":
            return

        order_id = self.selected_order_id()
        if order_id is None:
            QMessageBox.information(self, "Заказ", "Выберите заказ для удаления.")
            return

        answer = QMessageBox.warning(
            self,
            "Удаление заказа",
            "Удалить выбранный заказ и его состав?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            delete_order(order_id)
            self.load_orders()

    def selected_order_id(self):
        # ID хранится в скрытой колонке.
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return None
        row = selected_rows[0].row()
        return int(self.table.item(row, 0).text())

    def apply_role_rules(self):
        # Менеджер только просматривает заказы.
        is_admin = self.user["role"] == "admin"
        self.add_button.setVisible(is_admin)
        self.edit_button.setVisible(is_admin)
        self.delete_button.setVisible(is_admin)


# Форма добавления и редактирования заказа.
class OrderForm(QDialog):
    def __init__(self, users, order=None, parent=None):
        super().__init__(parent)
        self.users = users
        self.order = order or {}

        self.setWindowTitle("Заказ")
        self.setMinimumWidth(320)

        self.user_input = QComboBox()
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")

        for user in users:
            self.user_input.addItem(user["full_name"], user["id"])

        form = QFormLayout()
        form.addRow("Клиент:", self.user_input)
        form.addRow("Дата:", self.date_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

        self.fill_fields()

    def get_data(self):
        # Данные формы для записи в базу.
        return {
            "user_id": self.user_input.currentData(),
            "order_date": self.date_input.date().toString("yyyy-MM-dd"),
        }

    def fill_fields(self):
        # Заполнение полей при редактировании.
        user_id = self.order.get("user_id")
        if user_id:
            index = self.user_input.findData(user_id)
            if index >= 0:
                self.user_input.setCurrentIndex(index)

        order_date = self.order.get("order_date")
        if order_date:
            self.date_input.setDate(QDate.fromString(order_date, "yyyy-MM-dd"))
        else:
            self.date_input.setDate(QDate.currentDate())
