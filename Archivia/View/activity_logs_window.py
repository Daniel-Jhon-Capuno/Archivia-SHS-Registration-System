# activity_logs_window.py (Placed in /Archivia/View)

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QPushButton, QApplication
from PyQt6.QtCore import Qt
from utils import QSS_STYLESHEET
from datetime import datetime

class ActivityLogsWindow(QDialog):
    def __init__(self, parent, admin_controller_instance):
        super().__init__(parent)
        self.setWindowTitle("System Activity Logs (Audit Trail)")
        self.setFixedSize(1200, 650)
        self.center_on_screen()
        self.setModal(True)
        self.controller = admin_controller_instance # This is AdminController
        self.setStyleSheet(QSS_STYLESHEET)
        self.create_table_view()
        self.load_logs()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def create_table_view(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("System Activity Logs")
        title.setObjectName("h1Title")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addSpacing(20)

        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setObjectName("QTableWidget")

        columns = ("Timestamp", "Username", "User ID", "Activity Type", "Description")
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)

        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        main_layout.addWidget(self.table)
        main_layout.addSpacing(10)

        refresh_btn = QPushButton("REFRESH LOGS")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self.load_logs)
        main_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def load_logs(self):
        logs = self.controller.get_system_activity_logs()
        self.table.setRowCount(len(logs))

        for row_index, log in enumerate(logs):
            timestamp_str = log.get('timestamp', datetime.now()).strftime("%Y-%m-%d %H:%M:%S")

            values = (
                timestamp_str,
                log['username'],
                str(log['user_id']),
                log['activity_type'],
                log['description']
            )

            for col_index, value in enumerate(values):
                item = QTableWidgetItem(value)
                self.table.setItem(row_index, col_index, item)