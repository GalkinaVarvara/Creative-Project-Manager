import asyncio

from app.project_window import ProjectWindow

from qasync import asyncSlot

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QScrollArea,
    QVBoxLayout,
    QHBoxLayout,
    QButtonGroup,
    QMessageBox,
    QDialog
)

from app.project_card import ProjectCard
from app.project_dialog import ProjectDialog

from services import project_service
from services import data_service


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "Creative Projects Manager"
        )

        self.resize(1100, 750)
        self.setMinimumSize(850, 600)

        self.projects = []
        self.categories = []
        self.statistics = {}

        self.current_status = "all"
        self.busy = False

        self.setup_ui()

    def setup_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(20)

        # Боковое меню
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)

        sidebar_layout = QVBoxLayout(sidebar)

        logo = QLabel("Creative\nManager")
        logo.setObjectName("heading")

        sidebar_layout.addWidget(logo)
        sidebar_layout.addSpacing(25)

        projects_button = QPushButton("Проекты")
        projects_button.setCheckable(True)
        projects_button.setChecked(True)

        materials_button = QPushButton("Материалы")
        statistics_button = QPushButton("Статистика")

        # Эти разделы добавим позже
        materials_button.setEnabled(False)
        statistics_button.setEnabled(False)

        sidebar_layout.addWidget(projects_button)
        sidebar_layout.addWidget(materials_button)
        sidebar_layout.addWidget(statistics_button)
        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)

        # Основная область
        content = QWidget()
        content_layout = QVBoxLayout(content)

        main_layout.addWidget(content, 1)

        # Заголовок
        header = QHBoxLayout()

        heading = QLabel("Мои проекты")
        heading.setObjectName("heading")

        self.create_button = QPushButton(
            "+ Создать проект"
        )

        self.create_button.setObjectName("primary")

        self.create_button.clicked.connect(
            self.create_project
        )

        header.addWidget(heading)
        header.addStretch()
        header.addWidget(self.create_button)

        content_layout.addLayout(header)

        # Вкладки статусов
        tabs = QHBoxLayout()

        self.tab_group = QButtonGroup(self)
        self.tab_group.setExclusive(True)

        self.tab_buttons = {}

        statuses = [
            ("Все", "all"),
            ("Запланированные", "planned"),
            ("В процессе", "in_progress"),
            ("Завершённые", "completed")
        ]

        for label, status in statuses:

            button = QPushButton(label)
            button.setCheckable(True)

            self.tab_group.addButton(button)

            self.tab_buttons[status] = (
                button, label
            )

            button.clicked.connect(
                lambda checked=False, s=status:
                    self.change_status(s)
            )

            tabs.addWidget(button)

            if status == "all":
                button.setChecked(True)

        content_layout.addLayout(tabs)

        # Поиск и фильтрация
        filters = QHBoxLayout()

        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Поиск проектов..."
        )

        self.search_input.textChanged.connect(
            self.render_projects
        )

        self.category_filter = QComboBox()

        self.category_filter.addItem(
            "Все категории", None
        )

        self.category_filter.currentIndexChanged.connect(
            self.render_projects
        )

        filters.addWidget(self.search_input, 1)
        filters.addWidget(self.category_filter)

        content_layout.addLayout(filters)

        # Информация о загрузке
        self.info_label = QLabel("")
        self.info_label.setObjectName("secondary")

        content_layout.addWidget(self.info_label)

        # Прокручиваемый список проектов
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        self.cards_widget = QWidget()

        self.cards_layout = QVBoxLayout(
            self.cards_widget
        )

        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(12)

        scroll.setWidget(self.cards_widget)

        content_layout.addWidget(scroll, 1)

    def change_status(self, status):

        self.current_status = status
        self.render_projects()

    def clear_cards(self):

        while self.cards_layout.count():

            item = self.cards_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

    def update_tab_counts(self):

        for status, (button, label) in self.tab_buttons.items():

            if status == "all":
                count = len(self.projects)

            else:
                count = sum(
                    project[4] == status
                    for project in self.projects
                )

            button.setText(f"{label} ({count})")

    def render_projects(self):

        self.clear_cards()
        self.update_tab_counts()

        search = self.search_input.text().casefold()

        category_id = self.category_filter.currentData()

        category_names = dict(self.categories)

        count = 0

        for project in self.projects:

            if (
                self.current_status != "all"
                and project[4] != self.current_status
            ):
                continue

            if search not in project[1].casefold():
                continue

            if (
                category_id is not None
                and project[2] != category_id
            ):
                continue

            card = ProjectCard(
                project,
                category_names.get(
                    project[2], "Без категории"
                ),
                self.statistics.get(
                    project[0],
                    {"cost": 0, "progress": 0}
                )
            )
            card.open_requested.connect(
                self.open_project
            )

            card.edit_requested.connect(
                self.edit_project
            )

            card.delete_requested.connect(
                self.delete_project
            )

            card.setEnabled(not self.busy)

            self.cards_layout.addWidget(card)

            count += 1

        if count == 0:

            empty = QLabel(
                "В этом разделе пока нет проектов"
            )

            empty.setObjectName("secondary")

            self.cards_layout.addWidget(empty)

        self.cards_layout.addStretch()

    def set_busy(self, busy):

        self.busy = busy
        self.create_button.setEnabled(not busy)
        self.cards_widget.setEnabled(not busy)

    async def load_data(self):

        self.set_busy(True)

        self.info_label.setText(
            "Загрузка данных..."
        )

        try:
            projects, categories = await asyncio.gather(
                project_service.get_all_projects(),
                data_service.get_categories()
            )

            # Ограничиваем число одновременных запросов
            semaphore = asyncio.Semaphore(4)

            async def load_statistics(project_id):

                async with semaphore:

                    result = await (
                        project_service.get_project_statistics(
                            project_id
                        )
                    )

                    return project_id, result

            results = await asyncio.gather(
                *[
                    load_statistics(project[0])
                    for project in projects
                ]
            )

            self.projects = projects
            self.categories = categories
            self.statistics = dict(results)

            selected_category = (
                self.category_filter.currentData()
            )

            self.category_filter.blockSignals(True)
            self.category_filter.clear()

            self.category_filter.addItem(
                "Все категории", None
            )

            for category_id, name in self.categories:

                self.category_filter.addItem(
                    name, category_id
                )

            index = self.category_filter.findData(
                selected_category
            )

            self.category_filter.setCurrentIndex(
                max(index, 0)
            )

            self.category_filter.blockSignals(False)

            self.info_label.setText(
                f"Всего проектов: {len(self.projects)}"
            )

        except Exception as error:

            self.info_label.setText(
                "Не удалось загрузить данные"
            )

            QMessageBox.critical(
                self, "Ошибка загрузки", str(error)
            )

        finally:
            self.set_busy(False)
            self.render_projects()

    @asyncSlot()
    async def create_project(self):

        if self.busy:
            return

        if not self.categories:

            QMessageBox.warning(
                self,
                "Категории отсутствуют",
                "Сначала добавьте категории в базу данных"
            )

            return

        self.set_busy(True)

        try:
            dialog = ProjectDialog(
                self.categories, parent=self
            )

            if dialog.exec() == QDialog.DialogCode.Accepted:

                await project_service.create_project(
                    **dialog.get_data()
                )

                await self.load_data()

        except Exception as error:

            QMessageBox.critical(
                self, "Ошибка создания", str(error)
            )

        finally:
            self.set_busy(False)

    @asyncSlot(int)
    async def edit_project(self, project_id):

        if self.busy:
            return

        self.set_busy(True)

        try:
            project = await (
                project_service.get_project_by_id(
                    project_id
                )
            )

            if project is None:
                return

            dialog = ProjectDialog(
                self.categories,
                project,
                self
            )

            if dialog.exec() == QDialog.DialogCode.Accepted:

                await project_service.update_project(
                    project_id,
                    **dialog.get_data()
                )

                await self.load_data()

        except Exception as error:

            QMessageBox.critical(
                self, "Ошибка редактирования", str(error)
            )

        finally:
            self.set_busy(False)

    @asyncSlot(int)
    async def delete_project(self, project_id):

        if self.busy:
            return

        self.set_busy(True)

        try:
            answer = QMessageBox.question(
                self,
                "Удаление проекта",
                "Вы действительно хотите удалить проект?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if answer == QMessageBox.StandardButton.Yes:

                await project_service.delete_project(
                    project_id
                )

                await self.load_data()

        except Exception as error:

            QMessageBox.critical(
                self, "Ошибка удаления", str(error)
            )

        finally:
            self.set_busy(False)
    @asyncSlot(int)
    async def open_project(self, project_id):

        if self.busy:
            return

        self.set_busy(True)

        try:

            dialog = ProjectWindow(
                project_id, self
            )

            await dialog.load_data()

            finished = asyncio.get_running_loop().create_future()

            def on_finished(result):

                if not finished.done():
                    finished.set_result(result)

            dialog.finished.connect(on_finished)

            dialog.open()

            await finished

            await self.load_data()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Ошибка открытия проекта",
                str(error)
            )

        finally:
            self.set_busy(False)
