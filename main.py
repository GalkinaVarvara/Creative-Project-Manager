import sys
import asyncio

from PySide6.QtWidgets import QApplication
from qasync import QEventLoop

from app.menu import MainWindow
from app.styles import STYLE


def main():

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)

    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = MainWindow()
    window.show()

    app.aboutToQuit.connect(loop.stop)

    with loop:
        loop.create_task(window.load_data())
        loop.run_forever()


if __name__ == "__main__":
    main()
