# login_history_window.py (Placed in /Archivia/View)

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QPushButton, QApplication
from PyQt6.QtCore import Qt
from utils import QSS_STYLESHEET
from datetime import datetime

class LoginHistoryWindow(QDialog):
    def __init__(self, parent, admin_controller_instance):
        super().__init__(parent)
        self.setWindowTitle("User Login History")
        self.setFixedSize(1000, 650)
        self.center_on_screen()
        self.setModal(True)
        self.controller = admin_controller_instance # This is AdminController
        self.setStyleSheet(QSS_STYLESHEET)
        self.create_table_view()
        self.load_history()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def create_table_view(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("User Login History")
        title.setObjectName("h1Title")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addSpacing(20)

        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setObjectName("QTableWidget")

        columns = ("Session ID", "Username", "Login Time", "Logout Time")
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)

        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        main_layout.addWidget(self.table)
        main_layout.addSpacing(10)

        refresh_btn = QPushButton("REFRESH HISTORY")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self.load_history)
        main_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def load_history(self):
        history = self.controller.get_system_login_history()
        self.table.setRowCount(len(history))

        for row_index, record in enumerate(history):
            login_time_str = record.get('login_time', datetime.now()).strftime("%Y-%m-%d %H:%M:%S")

            logout_time = record.get('logout_time')
            logout_time_str = logout_time.strftime("%Y-%m-%d %H:%M:%S") if logout_time else "Active"

            values = (
                str(record['session_id']),
                record['username'],
                login_time_str,
                logout_time_str
            )

            for col_index, value in enumerate(values):
                item = QTableWidgetItem(value)
                self.table.setItem(row_index, col_index, item)