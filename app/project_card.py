from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QProgressBar,
    QVBoxLayout,
    QHBoxLayout
)


STATUSES = {
    "planned": "Запланирован",
    "in_progress": "В процессе",
    "completed": "Завершён"
}


class ProjectCard(QFrame):

    open_requested = Signal(int)
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, project, category, statistics):
        super().__init__()

        self.project_id = project[0]

        self.setObjectName("projectCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(10)

        # Название и статус
        header = QHBoxLayout()

        title = QLabel(project[1])
        title.setObjectName("cardTitle")
        title.setWordWrap(True)

        status = QLabel(
            STATUSES.get(project[4], project[4])
        )

        colors = {
            "planned": "#817989",
            "in_progress": "#8065A6",
            "completed": "#32825C"
        }

        status.setStyleSheet(
            f"color: {colors.get(project[4], '#817989')};"
        )

        header.addWidget(title)
        header.addStretch()
        header.addWidget(status)

        layout.addLayout(header)

        # Категория
        category_label = QLabel(category)
        category_label.setObjectName("secondary")
        layout.addWidget(category_label)

        # Описание
        if project[3]:
            description = QLabel(project[3])
            description.setWordWrap(True)
            layout.addWidget(description)

        # Прогресс
        progress = statistics["progress"]

        layout.addWidget(
            QLabel(f"Прогресс: {progress:g}%")
        )

        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(round(progress))
        progress_bar.setTextVisible(False)

        layout.addWidget(progress_bar)

        # Стоимость
        cost = statistics["cost"]

        layout.addWidget(
            QLabel(f"Расходы: {cost:.2f} ₽")
        )

        # Срок завершения
        if project[6]:
            deadline = project[6].strftime("%d.%m.%Y")
            layout.addWidget(
                QLabel(f"Срок завершения: {deadline}")
            )

        # Кнопки
        buttons = QHBoxLayout()


        open_button = QPushButton("Открыть")
        edit_button = QPushButton("Редактировать")
        delete_button = QPushButton("Удалить")

        open_button.setObjectName("primary")
        delete_button.setObjectName("danger")

        open_button.clicked.connect(
            lambda: self.open_requested.emit(
            self.project_id
            )
        )

        edit_button.clicked.connect(
            lambda: self.edit_requested.emit(
                self.project_id
            )
        )

        delete_button.clicked.connect(
            lambda: self.delete_requested.emit(
                self.project_id
            )
        )

        buttons.addStretch()
        buttons.addWidget(open_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)
