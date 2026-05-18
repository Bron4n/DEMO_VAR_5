from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from services.auth_service import authenticate


# Окно авторизации и входа гостем.
class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.user = None
        self.setWindowTitle("Авторизация")
        self.setFixedWidth(390)

        title = QLabel("Учет мебели")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 8px;")

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Например: admin")

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Например: 123")

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFormAlignment(Qt.AlignmentFlag.AlignCenter)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(10)
        form.addRow("Логин:", self.login_input)
        form.addRow("Пароль:", self.password_input)

        self.login_button = QPushButton("Войти")
        self.guest_button = QPushButton("Войти как гость")
        self.cancel_button = QPushButton("Отмена")

        buttons = QVBoxLayout()
        buttons.addWidget(self.login_button)
        buttons.addWidget(self.guest_button)
        buttons.addWidget(self.cancel_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(14)
        layout.addWidget(title)
        layout.addLayout(form)
        layout.addLayout(buttons)

        self.login_button.clicked.connect(self.try_login)
        self.guest_button.clicked.connect(self.login_as_guest)
        self.cancel_button.clicked.connect(self.reject)
        self.password_input.returnPressed.connect(self.try_login)

    def try_login(self):
        # Проверка логина и пароля.
        user = authenticate(self.login_input.text(), self.password_input.text())
        if not user:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            return

        self.user = user
        self.accept()

    def login_as_guest(self):
        # Гость смотрит товары без поиска и редактирования.
        self.user = {
            "id": None,
            "full_name": "Гость",
            "login": "guest",
            "role": "guest",
        }
        self.accept()
