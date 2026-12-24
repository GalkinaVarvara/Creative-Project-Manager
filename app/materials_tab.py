from decimal import Decimal

from qasync import asyncSlot

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QHeaderView,
    QAbstractItemView,
    QInputDialog
)

from repositories import material_repository as repo
from services.data_service import run_operation


class MaterialsTab(QWidget):

    def __init__(self, project_window):
        super().__init__()

        self.window = project_window
        self.project_id = project_window.project_id
        self.rows = []

        layout = QVBoxLayout(self)

        self.table = QTableWidget(0, 5)

        self.table.setHorizontalHeaderLabels([
            "Материал",
            "Ед. изм.",
            "Количество",
            "Цена за ед.",
            "Стоимость"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.table)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ Добавить материал")
        edit_button = QPushButton("Редактировать")
        delete_button = QPushButton("Удалить")

        add_button.setObjectName("primary")
        delete_button.setObjectName("danger")

        add_button.clicked.connect(self.add_material)
        edit_button.clicked.connect(self.edit_material)
        delete_button.clicked.connect(self.delete_material)

        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

    def set_data(self, rows):

        self.rows = rows
        self.table.setRowCount(len(rows))

        for i, row in enumerate(rows):

            values = [
                row[1],
                row[2],
                str(row[3]),
                f"{row[4]:.2f}",
                f"{row[5]:.2f}"
            ]

            for j, value in enumerate(values):

                self.table.setItem(
                    i, j, QTableWidgetItem(value)
                )

    def selected_material(self):

        index = self.table.currentRow()

        if index < 0:
            return None

        return self.rows[index]

    def ask_quantity_price(self, quantity=1, price=0):

        quantity, ok = QInputDialog.getDouble(
            self,
            "Количество",
            "Количество материала:",
            float(quantity),
            0.001,
            1000000,
            3
        )

        if not ok:
            return None

        price, ok = QInputDialog.getDouble(
            self,
            "Цена",
            "Цена за единицу:",
            float(price),
            0,
            1000000,
            2
        )

        if not ok:
            return None

        return Decimal(str(quantity)), Decimal(str(price))

    @asyncSlot()
    async def add_material(self):

        async def operation():

            materials = await run_operation(
                repo.get_all_materials
            )

            used_ids = {
                row[0] for row in self.rows
            }

            available = {
                f"{name} ({unit}) — #{material_id}": material_id
                for material_id, name, unit in materials
                if material_id not in used_ids
            }

            options = [
                "Создать новый материал",
                *available.keys()
            ]

            choice, ok = QInputDialog.getItem(
                self,
                "Материал",
                "Выберите материал:",
                options,
                0,
                False
            )

            if not ok:
                return

            if choice == "Создать новый материал":

                name, ok = QInputDialog.getText(
                    self,
                    "Новый материал",
                    "Название:"
                )

                if not ok or not name.strip():
                    return

                unit, ok = QInputDialog.getText(
                    self,
                    "Единица измерения",
                    "Например: шт., м, г, моток"
                )

                if not ok or not unit.strip():
                    return

                values = self.ask_quantity_price()

                if values is None:
                    return

                material_id = await run_operation(
                    repo.create_material,
                    name.strip(),
                    unit.strip()
                )

            else:

                material_id = available[choice]
                values = self.ask_quantity_price()

                if values is None:
                    return

            quantity, price = values

            await run_operation(
                repo.add_material_to_project,
                self.project_id,
                material_id,
                quantity,
                price
            )

        await self.window.perform(operation)

    @asyncSlot()
    async def edit_material(self):

        row = self.selected_material()

        if row is None:
            return

        async def operation():

            values = self.ask_quantity_price(
                row[3], row[4]
            )

            if values is None:
                return

            quantity, price = values

            await run_operation(
                repo.update_project_material,
                self.project_id,
                row[0],
                quantity,
                price
            )

        await self.window.perform(operation)

    @asyncSlot()
    async def delete_material(self):

        row = self.selected_material()

        if row is None:
            return

        async def operation():

            if not self.window.confirm(
                "Убрать материал из проекта?"
            ):
                return

            await run_operation(
                repo.remove_material_from_project,
                self.project_id,
                row[0]
            )

        await self.window.perform(operation)
