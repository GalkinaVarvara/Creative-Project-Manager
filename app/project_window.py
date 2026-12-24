import asyncio

from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QProgressBar,
    QPushButton,
    QMessageBox
)

from app.materials_tab import MaterialsTab
from app.stages_tab import StagesTab
from app.notes_tab import NotesTab
from app.project_card import STATUSES

from services import project_service
from services import data_service


class ProjectWindow(QDialog):

    def __init__(self, project_id, parent=None):
        super().__init__(parent)

        self.project_id = project_id
        self.busy = False

        self.setWindowTitle("Информация о проекте")
        self.resize(850, 650)

        layout = QVBoxLayout(self)

        # Название проекта
        self.title_label = QLabel("Проект")
        self.title_label.setObjectName("heading")

        layout.addWidget(self.title_label)

        # Статус
        self.status_label = QLabel("")
        self.status_label.setObjectName("secondary")

        layout.addWidget(self.status_label)

        # Описание
        self.description_label = QLabel("")
        self.description_label.setWordWrap(True)

        layout.addWidget(self.description_label)

        # Статистика
        statistics_layout = QHBoxLayout()

        self.cost_label = QLabel("Расходы: 0 ₽")
        self.progress_label = QLabel("Прогресс: 0%")

        statistics_layout.addWidget(self.cost_label)
        statistics_layout.addStretch()
        statistics_layout.addWidget(self.progress_label)

        layout.addLayout(statistics_layout)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setTextVisible(False)

        layout.addWidget(self.progress_bar)

        # Вкладки
        self.tabs = QTabWidget()

        self.materials_tab = MaterialsTab(self)
        self.stages_tab = StagesTab(self)
        self.notes_tab = NotesTab(self)

        self.tabs.addTab(
            self.materials_tab, "Материалы"
        )

        self.tabs.addTab(
            self.stages_tab, "Этапы"
        )

        self.tabs.addTab(
            self.notes_tab, "Заметки"
        )

        layout.addWidget(self.tabs, 1)

        # Нижняя панель
        footer = QHBoxLayout()

        self.info_label = QLabel("")
        self.info_label.setObjectName("secondary")

        self.close_button = QPushButton("Закрыть")
        self.close_button.clicked.connect(self.accept)

        footer.addWidget(self.info_label)
        footer.addStretch()
        footer.addWidget(self.close_button)

        layout.addLayout(footer)

    def set_busy(self, busy):

        self.busy = busy
        self.tabs.setEnabled(not busy)
        self.close_button.setEnabled(not busy)

        self.info_label.setText(
            "Загрузка..." if busy else ""
        )

    def confirm(self, message):

        answer = QMessageBox.question(
            self,
            "Подтверждение",
            message,
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        return answer == QMessageBox.StandardButton.Yes

    async def load_data(self):

        project, details, statistics = await asyncio.gather(
            project_service.get_project_by_id(
                self.project_id
            ),
            data_service.get_project_details(
                self.project_id
            ),
            project_service.get_project_statistics(
                self.project_id
            )
        )

        if project is None:
            raise ValueError("Проект не найден")

        self.title_label.setText(project[1])

        self.status_label.setText(
            STATUSES.get(project[4], project[4])
        )

        self.description_label.setText(
            project[3] or "Описание отсутствует"
        )

        self.materials_tab.set_data(
            details["materials"]
        )

        self.stages_tab.set_data(
            details["stages"]
        )

        self.notes_tab.set_data(
            details["notes"]
        )

        cost = statistics["cost"]
        progress = statistics["progress"]

        self.cost_label.setText(
            f"Расходы: {cost:.2f} ₽"
        )

        self.progress_label.setText(
            f"Прогресс: {progress:g}%"
        )

        self.progress_bar.setValue(
            round(progress)
        )

    async def perform(self, operation):

        if self.busy:
            return

        self.set_busy(True)

        try:

            await operation()
            await self.load_data()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Ошибка",
                str(error)
            )

            try:
                await self.load_data()
            except Exception:
                pass

        finally:
            self.set_busy(False)

    def reject(self):

        if not self.busy:
            super().reject()

    def closeEvent(self, event):

        if self.busy:
            event.ignore()
        else:
            super().closeEvent(event)
