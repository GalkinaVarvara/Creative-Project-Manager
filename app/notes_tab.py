from qasync import asyncSlot

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QInputDialog
)

from repositories import note_repository as repo
from services.data_service import run_operation


class NotesTab(QWidget):

    def __init__(self, project_window):
        super().__init__()

        self.window = project_window
        self.project_id = project_window.project_id
        self.rows = []

        layout = QVBoxLayout(self)

        self.note_list = QListWidget()
        self.note_list.setWordWrap(True)

        layout.addWidget(self.note_list)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ Добавить заметку")
        edit_button = QPushButton("Редактировать")
        delete_button = QPushButton("Удалить")

        add_button.setObjectName("primary")
        delete_button.setObjectName("danger")

        add_button.clicked.connect(self.add_note)
        edit_button.clicked.connect(self.edit_note)
        delete_button.clicked.connect(self.delete_note)

        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

    def set_data(self, rows):

        self.rows = rows
        self.note_list.clear()

        for note_id, content, created_at in rows:

            date = created_at.strftime(
                "%d.%m.%Y %H:%M"
            )

            item = QListWidgetItem(
                f"{date}\n\n{content}"
            )

            self.note_list.addItem(item)

    def selected_note(self):

        index = self.note_list.currentRow()

        if index < 0:
            return None

        return self.rows[index]

    @asyncSlot()
    async def add_note(self):

        async def operation():

            content, ok = QInputDialog.getMultiLineText(
                self,
                "Новая заметка",
                "Текст заметки:"
            )

            if not ok or not content.strip():
                return

            await run_operation(
                repo.create_note,
                self.project_id,
                content.strip()
            )

        await self.window.perform(operation)

    @asyncSlot()
    async def edit_note(self):

        row = self.selected_note()

        if row is None:
            return

        async def operation():

            content, ok = QInputDialog.getMultiLineText(
                self,
                "Редактирование заметки",
                "Текст:",
                row[1]
            )

            if not ok or not content.strip():
                return

            await run_operation(
                repo.update_note,
                row[0],
                content.strip()
            )

        await self.window.perform(operation)

    @asyncSlot()
    async def delete_note(self):

        row = self.selected_note()

        if row is None:
            return

        async def operation():

            if not self.window.confirm(
                "Удалить выбранную заметку?"
            ):
                return

            await run_operation(
                repo.delete_note,
                row[0]
            )

        await self.window.perform(operation)
