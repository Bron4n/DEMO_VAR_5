import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon

from database.db import BASE_DIR
from database.init_db import init_database
from ui.login_window import LoginWindow
from ui.products_window import ProductsWindow


# Управляет переходом между окном входа и главным окном.
class AppController:
    def __init__(self):
        self.window = None

    # Показывает авторизацию и открывает товары после входа.
    def show_login(self):
        login_window = LoginWindow()
        if login_window.exec() != LoginWindow.DialogCode.Accepted:
            QApplication.quit()
            return False

        self.window = ProductsWindow(login_window.user)
        self.window.logout_requested.connect(self.logout)
        self.window.show()
        return True

    # Возвращает пользователя на окно авторизации.
    def logout(self):
        if self.window:
            self.window.close()
            self.window = None
        self.show_login()


def main():
    init_database()

    app = QApplication(sys.argv)
    app.setApplicationName("Учет мебели")
    app.setWindowIcon(QIcon(str(BASE_DIR / "resources" / "Icon.ico")))
    app.setStyleSheet(
        """
        QWidget {
            color: #111111;
            background-color: #F7F7F7;
            font-size: 13px;
        }
        QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {
            color: #111111;
            background-color: #FFFFFF;
            border: 1px solid #BDBDBD;
            padding: 4px;
        }
        QPushButton {
            color: #111111;
            background-color: #EDEDED;
            border: 1px solid #AFAFAF;
            padding: 6px 10px;
        }
        QTableWidget {
            color: #111111;
            background-color: #FFFFFF;
            gridline-color: #CFCFCF;
        }
        QHeaderView::section {
            color: #111111;
            background-color: #E6E6E6;
            border: 1px solid #C0C0C0;
            padding: 4px;
        }
        """
    )

    controller = AppController()
    if not controller.show_login():
        return
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
