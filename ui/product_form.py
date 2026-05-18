from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFileDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
)

from database.db import BASE_DIR


# Форма добавления и редактирования товара.
class ProductForm(QDialog):
    def __init__(self, categories, suppliers, manufacturers, product=None, parent=None):
        super().__init__(parent)
        self.categories = categories
        self.suppliers = suppliers
        self.manufacturers = manufacturers
        self.product = product or {}
        self.original_image_path = self.product.get("image_path")

        self.setWindowTitle("Товар")
        self.setMinimumWidth(420)

        self.id_input = QLineEdit()
        self.id_input.setReadOnly(True)
        self.name_input = QLineEdit()
        self.category_input = QComboBox()
        self.description_input = QTextEdit()
        self.description_input.setFixedHeight(80)
        self.manufacturer_input = QComboBox()
        self.manufacturer_input.setEditable(True)
        self.supplier_input = QComboBox()
        self.price_input = QDoubleSpinBox()
        self.discount_input = QSpinBox()
        self.quantity_input = QSpinBox()
        self.unit_input = QLineEdit()
        self.image_input = QLineEdit()
        self.image_input.setReadOnly(True)
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(150, 100)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_button = QPushButton("Выбрать фото")

        self.price_input.setMaximum(10_000_000)
        self.price_input.setDecimals(2)
        self.discount_input.setRange(0, 100)
        self.quantity_input.setRange(0, 100_000)

        for category in categories:
            self.category_input.addItem(category["name"], category["id"])

        for supplier in suppliers:
            self.supplier_input.addItem(supplier["name"], supplier["id"])

        for manufacturer in manufacturers:
            self.manufacturer_input.addItem(manufacturer)

        image_layout = QHBoxLayout()
        image_layout.addWidget(self.image_input, 1)
        image_layout.addWidget(self.image_button)

        form = QFormLayout()
        if self.product:
            form.addRow("ID:", self.id_input)
        form.addRow("Название:", self.name_input)
        form.addRow("Категория:", self.category_input)
        form.addRow("Описание:", self.description_input)
        form.addRow("Производитель:", self.manufacturer_input)
        form.addRow("Поставщик:", self.supplier_input)
        form.addRow("Цена:", self.price_input)
        form.addRow("Скидка (%):", self.discount_input)
        form.addRow("Количество:", self.quantity_input)
        form.addRow("Ед. изм.:", self.unit_input)
        form.addRow("Фото:", self.image_preview)
        form.addRow("Картинка:", image_layout)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

        self.image_button.clicked.connect(self.choose_image)
        self._fill_fields()

    def get_data(self):
        # Проверка полей перед сохранением.
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название товара")
            return None

        if self.price_input.value() <= 0:
            QMessageBox.warning(self, "Ошибка", "Цена должна быть больше 0")
            return None

        return {
            "name": name,
            "category_id": self.category_input.currentData(),
            "description": self.description_input.toPlainText().strip(),
            "manufacturer": self.manufacturer_input.currentText().strip(),
            "supplier_id": self.supplier_input.currentData(),
            "price": self.price_input.value(),
            "discount": self.discount_input.value(),
            "quantity": self.quantity_input.value(),
            "unit": self.unit_input.text().strip() or "шт",
            "image_path": self.image_input.text().strip() or "resources/picture.png",
        }

    def accept(self):
        # Если данные неверные, форма не закрывается.
        if self.get_data() is None:
            return
        super().accept()

    def choose_image(self):
        # Фото сохраняется в папку приложения с размером до 300x200.
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)",
        )
        if not file_name:
            return

        source = Path(file_name)
        target_dir = BASE_DIR / "resources" / "images"
        target_dir.mkdir(exist_ok=True)
        target_name = f"product_{datetime.now().strftime('%Y%m%d_%H%M%S')}{source.suffix}"
        target = target_dir / target_name

        pixmap = QPixmap(str(source))
        if pixmap.isNull():
            QMessageBox.warning(self, "Ошибка", "Не удалось загрузить выбранное изображение.")
            return

        scaled = pixmap.scaled(
            300,
            200,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        if not scaled.save(str(target)):
            QMessageBox.warning(self, "Ошибка", "Не удалось сохранить изображение в папку приложения.")
            return

        relative_path = target.relative_to(BASE_DIR).as_posix()
        self.image_input.setText(relative_path)
        self._show_preview(relative_path)

    def delete_old_image_if_needed(self):
        # Старое фото удаляется только из resources/images.
        new_image_path = self.image_input.text().strip()
        if not self.original_image_path or self.original_image_path == new_image_path:
            return
        if self.original_image_path == "resources/picture.png":
            return

        old_path = BASE_DIR / self.original_image_path
        images_dir = BASE_DIR / "resources" / "images"
        if old_path.exists() and images_dir in old_path.parents:
            old_path.unlink()

    def _fill_fields(self):
        # Заполнение формы при редактировании.
        self.id_input.setText(str(self.product.get("id", "")))
        self.name_input.setText(self.product.get("name", ""))
        self.description_input.setPlainText(self.product.get("description", "") or "")
        self.price_input.setValue(float(self.product.get("price", 0) or 0))
        self.discount_input.setValue(int(self.product.get("discount", 0) or 0))
        self.quantity_input.setValue(int(self.product.get("quantity", 0) or 0))
        self.unit_input.setText(self.product.get("unit", "шт") or "шт")
        image_path = self.product.get("image_path", "resources/picture.png") or "resources/picture.png"
        self.image_input.setText(image_path)
        self._show_preview(image_path)
        self._set_combo_value(self.category_input, self.product.get("category_id"))
        self._set_combo_value(self.supplier_input, self.product.get("supplier_id"))
        self._set_combo_text(self.manufacturer_input, self.product.get("manufacturer", ""))

    def _set_combo_value(self, combo, value):
        # Выбор элемента списка по ID.
        if value is None:
            return
        index = combo.findData(value)
        if index >= 0:
            combo.setCurrentIndex(index)

    def _set_combo_text(self, combo, text):
        # Производителя можно выбрать или вписать вручную.
        if not text:
            return
        index = combo.findText(text)
        if index >= 0:
            combo.setCurrentIndex(index)
        else:
            combo.setEditText(text)

    def _show_preview(self, image_path):
        # Показ миниатюры выбранного изображения.
        path = BASE_DIR / image_path if image_path else BASE_DIR / "resources" / "picture.png"
        if not path.exists():
            path = BASE_DIR / "resources" / "picture.png"

        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            self.image_preview.setText("Нет фото")
            return

        self.image_preview.setPixmap(
            pixmap.scaled(
                150,
                100,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
