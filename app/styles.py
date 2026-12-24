STYLE = """
QMainWindow, QDialog {
    background-color: #F8F7FB;
}

QWidget {
    font-family: Segoe UI;
    font-size: 14px;
    color: #39343F;
}

QFrame#sidebar {
    background-color: #EFEBF6;
    border-radius: 12px;
}

QFrame#projectCard {
    background-color: white;
    border: 1px solid #E5DFED;
    border-radius: 12px;
}

QLabel#heading {
    font-size: 26px;
    font-weight: bold;
}

QLabel#cardTitle {
    font-size: 18px;
    font-weight: bold;
}

QLabel#secondary {
    color: #817989;
}

QPushButton {
    background-color: #E8E1F2;
    border: none;
    border-radius: 8px;
    padding: 10px 15px;
}

QPushButton:hover {
    background-color: #D9CDEB;
}

QPushButton:checked {
    background-color: #CFC0E5;
    color: #604580;
}

QPushButton#primary {
    background-color: #8065A6;
    color: white;
}

QPushButton#primary:hover {
    background-color: #6C5390;
}

QPushButton#danger {
    background-color: #F5E0E5;
    color: #A34C60;
}

QPushButton:disabled {
    background-color: #EEEEEE;
    color: #AAAAAA;
}

QLineEdit, QComboBox, QTextEdit, QDateEdit {
    background-color: white;
    border: 1px solid #DDD5E7;
    border-radius: 8px;
    padding: 8px;
}

QProgressBar {
    background-color: #EAE6F0;
    border: none;
    border-radius: 5px;
    text-align: center;
    min-height: 12px;
}

QProgressBar::chunk {
    background-color: #9783BF;
    border-radius: 5px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #F0EDF5;
    width: 10px;
}

QScrollBar::handle:vertical {
    background-color: #CFC3DE;
    border-radius: 5px;
}

  QTabWidget::pane {
    background-color: #FFFFFF;
    border: 1px solid #E5DFED;
    border-radius: 8px;
}

QTabBar::tab {
    background-color: #EFEBF6;
    padding: 12px 25px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QTabBar::tab:selected {
    background-color: #DAD0EB;
    color: #604580;
}

QTableWidget, QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #E5DFED;
    border-radius: 8px;
    padding: 5px;
    selection-background-color: #DED3EF;
    selection-color: #39343F;
    gridline-color: #EFEBF6;
}

QHeaderView::section {
    background-color: #EFEBF6;
    padding: 10px;
    border: none;
    font-weight: bold;
}

QListWidget::item {
    padding: 12px;
    border-bottom: 1px solid #EFEBF6;
}

QListWidget::item:selected {
    background-color: #DED3EF;
    color: #39343F;
}

"""
