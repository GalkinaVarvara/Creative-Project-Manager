from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDateEdit,
    QCheckBox,
    QDialogButtonBox,
    QMessageBox
)


class ProjectDialog(QDialog):

    def __init__(self, categories, project=None, parent=None):
        super().__init__(parent)

        self.setWindowTitle(
            "Редактирование проекта"
            if project else "Создание проекта"
        )

        self.resize(450, 450)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Название
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText(
            "Название творческого проекта"
        )

        # Категория
        self.category_input = QComboBox()

        for category_id, name in categories:
            self.category_input.addItem(
                name, category_id
            )

        # Описание
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText(
            "Описание, идеи, особенности проекта..."
        )

        # Статус
        self.status_input = QComboBox()

        self.status_input.addItem(
            "Запланирован", "planned"
        )

        self.status_input.addItem(
            "В процессе", "in_progress"
        )

        self.status_input.addItem(
            "Завершён", "completed"
        )

        # Дата начала
        self.start_enabled = QCheckBox(
            "Указать дату начала"
        )

        self.start_input = QDateEdit(
            QDate.currentDate()
        )

        self.start_input.setCalendarPopup(True)
        self.start_input.setDisplayFormat("dd.MM.yyyy")
        self.start_input.setEnabled(False)

        self.start_enabled.toggled.connect(
            self.start_input.setEnabled
        )

        # Срок завершения
        self.deadline_enabled = QCheckBox(
            "Указать срок завершения"
        )

        self.deadline_input = QDateEdit(
            QDate.currentDate()
        )

        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setDisplayFormat("dd.MM.yyyy")
        self.deadline_input.setEnabled(False)

        self.deadline_enabled.toggled.connect(
            self.deadline_input.setEnabled
        )

        # Размещение элементов
        form.addRow("Название:", self.title_input)
        form.addRow("Категория:", self.category_input)
        form.addRow("Описание:", self.description_input)
        form.addRow("Статус:", self.status_input)
        form.addRow(self.start_enabled)
        form.addRow("Дата начала:", self.start_input)
        form.addRow(self.deadline_enabled)
        form.addRow("Срок:", self.deadline_input)

        layout.addLayout(form)

        # Кнопки сохранения и отмены
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.button(
            QDialogButtonBox.StandardButton.Save
        ).setText("Сохранить")

        buttons.button(
            QDialogButtonBox.StandardButton.Cancel
        ).setText("Отмена")

        buttons.accepted.connect(self.validate)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        if project:
            self.fill_project(project)

    def fill_project(self, project):

        self.title_input.setText(project[1])

        category_index = self.category_input.findData(
            project[2]
        )

        self.category_input.setCurrentIndex(
            category_index
        )

        self.description_input.setPlainText(
            project[3] or ""
        )

        status_index = self.status_input.findData(
            project[4]
        )

        self.status_input.setCurrentIndex(status_index)

        if project[5]:
            self.start_enabled.setChecked(True)

            self.start_input.setDate(
                QDate(
                    project[5].year,
                    project[5].month,
                    project[5].day
                )
            )

        if project[6]:
            self.deadline_enabled.setChecked(True)

            self.deadline_input.setDate(
                QDate(
                    project[6].year,
                    project[6].month,
                    project[6].day
                )
            )

    def get_data(self):

        return {
            "title": self.title_input.text().strip(),

            "category_id":
                self.category_input.currentData(),

            "status":
                self.status_input.currentData(),

            "description":
                self.description_input.toPlainText().strip()
                or None,

            "start_date":
                self.start_input.date().toPython()
                if self.start_enabled.isChecked()
                else None,

            "deadline":
                self.deadline_input.date().toPython()
                if self.deadline_enabled.isChecked()
                else None
        }

    def validate(self):

        data = self.get_data()

        if not data["title"]:
            QMessageBox.warning(
                self, "Ошибка", "Введите название проекта"
            )
            return

        if data["category_id"] is None:
            QMessageBox.warning(
                self, "Ошибка", "Выберите категорию"
            )
            return

        if data["status"] is None:
            QMessageBox.warning(
                self, "Ошибка", "Выберите статус"
            )
            return

        start = data["start_date"]
        deadline = data["deadline"]

        if start and deadline and deadline < start:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Срок завершения раньше даты начала"
            )
            return

        self.accept()
