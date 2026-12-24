from qasync import asyncSlot

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QInputDialog
)

from repositories import stage_repository as repo
from services.data_service import run_operation


class StagesTab(QWidget):

    def __init__(self, project_window):
        super().__init__()

        self.window = project_window
        self.project_id = project_window.project_id
        self.rows = []

        layout = QVBoxLayout(self)

        self.stage_list = QListWidget()

        self.stage_list.itemChanged.connect(
            self.change_completed
        )

        layout.addWidget(self.stage_list)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ Добавить этап")
        edit_button = QPushButton("Редактировать")
        delete_button = QPushButton("Удалить")

        add_button.setObjectName("primary")
        delete_button.setObjectName("danger")

        add_button.clicked.connect(self.add_stage)
        edit_button.clicked.connect(self.edit_stage)
        delete_button.clicked.connect(self.delete_stage)

        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

    def set_data(self, rows):

        self.rows = rows

        self.stage_list.blockSignals(True)
        self.stage_list.clear()

        for stage_id, title, completed, position in rows:

            item = QListWidgetItem(title)

            item.setData(
                Qt.ItemDataRole.UserRole,
                stage_id
            )

            item.setFlags(
                item.flags()
                | Qt.ItemFlag.ItemIsUserCheckable
            )

            item.setCheckState(
                Qt.CheckState.Checked
                if completed
                else Qt.CheckState.Unchecked
            )

            font = item.font()
            font.setStrikeOut(completed)
            item.setFont(font)

            self.stage_list.addItem(item)

        self.stage_list.blockSignals(False)

    def selected_stage(self):

        index = self.stage_list.currentRow()

        if index < 0:
            return None

        return self.rows[index]

    @asyncSlot()
    async def add_stage(self):

        async def operation():

            title, ok = QInputDialog.getText(
                self,
                "Новый этап",
                "Название этапа:"
            )

            if not ok or not title.strip():
                return

            position = max(
                (row[3] for row in self.rows),
                default=0
            ) + 1

            await run_operation(
                repo.create_stage,
                self.project_id,
                title.strip(),
                position
            )

        await self.window.perform(operation)

    @asyncSlot()
    async def edit_stage(self):

        row = self.selected_stage()

        if row is None:
            return

        async def operation():

            title, ok = QInputDialog.getText(
                self,
                "Редактирование этапа",
                "Название:",
                text=row[1]
            )

            if not ok or not title.strip():
                return

            position, ok = QInputDialog.getInt(
                self,
                "Порядок этапа",
                "Позиция:",
                row[3],
                1,
                100000
            )

            if not ok:
                return

            await run_operation(
                repo.update_stage,
                row[0],
                title.strip(),
                position
            )

        await self.window.perform(operation)

    @asyncSlot()
    async def delete_stage(self):

        row = self.selected_stage()

        if row is None:
            return

        async def operation():

            if not self.window.confirm(
                "Удалить выбранный этап?"
            ):
                return

            await run_operation(
                repo.delete_stage,
                row[0]
            )

        await self.window.perform(operation)

    @asyncSlot(QListWidgetItem)
    async def change_completed(self, item):

        stage_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        completed = (
            item.checkState()
            == Qt.CheckState.Checked
        )

        async def operation():

            await run_operation(
                repo.set_stage_completed,
                stage_id,
                completed
            )

        await self.window.perform(operation)
