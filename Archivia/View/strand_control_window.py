# strand_control_window.py (Placed in /Archivia/View)

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QTableWidgetItem, \
    QHeaderView, QAbstractItemView, QPushButton, QMessageBox, QWidget, QApplication
from PyQt6.QtCore import Qt
from utils import QSS_STYLESHEET


class StrandControlWindow(QDialog):
    def __init__(self, parent, admin_controller_instance):
        super().__init__(parent)
        self.setWindowTitle("Strand Enrollment Control")
        self.setFixedSize(700, 500)
        self.center_on_screen()
        self.setModal(True)
        self.controller = admin_controller_instance  # This is AdminController
        self.setStyleSheet(QSS_STYLESHEET)
        self.create_table_view()
        self.load_strand_status()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def create_table_view(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Strand Enrollment Status")
        title.setObjectName("h1Title")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addSpacing(20)

        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setObjectName("QTableWidget")

        # Removed grid lines for cleaner modern look (handled by CSS now)
        self.table.setShowGrid(False)

        columns = ("Strand", "Status", "Capacity", "Control")
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)

        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        # Force a minimum row height so buttons don't get squashed
        self.table.verticalHeader().setDefaultSectionSize(60)

        main_layout.addWidget(self.table)
        main_layout.addSpacing(10)

        refresh_btn = QPushButton("REFRESH STATUS")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self.load_strand_status)
        main_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def load_strand_status(self):
        status_data = self.controller.get_strand_status_controller()
        self.table.setRowCount(len(status_data))

        for row_index, data in enumerate(status_data):
            strand_name = data['strand_name']
            count = data['current_count']
            capacity = data['capacity']
            is_locked = data['is_locked']

            self.table.setItem(row_index, 0, QTableWidgetItem(strand_name))

            if count >= capacity:
                status_text = f"{count} / {capacity} (FULL)"
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(Qt.GlobalColor.red)
            elif is_locked:
                status_text = f"{count} / {capacity} (LOCKED)"
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(Qt.GlobalColor.gray)
            else:
                status_text = f"{count} / {capacity}"
                status_item = QTableWidgetItem(status_text)
                status_item.setForeground(Qt.GlobalColor.darkGreen)

            # Align text to center
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_index, 1, status_item)

            cap_item = QTableWidgetItem(str(capacity))
            cap_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_index, 2, cap_item)

            # Button Container
            control_widget = QWidget()
            control_layout = QHBoxLayout(control_widget)
            control_layout.setContentsMargins(10, 5, 10, 5)  # Padding inside the cell
            control_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            action_btn = QPushButton("UNLOCK" if is_locked else "LOCK")
            action_btn.setObjectName("deleteButton" if not is_locked else "accentButton")

            # Explicitly set cursor to pointing hand
            action_btn.setCursor(Qt.CursorShape.PointingHandCursor)

            action_btn.clicked.connect(lambda checked, name=strand_name, lock_state=is_locked:
                                       self.toggle_strand_lock(name, not lock_state))

            control_layout.addWidget(action_btn)
            self.table.setCellWidget(row_index, 3, control_widget)

    def toggle_strand_lock(self, strand_name, lock_state):
        """Calls the controller to change the lock status and refreshes the view."""
        action = "lock" if lock_state else "unlock"

        if lock_state:
            warning_message = f"Are you sure you want to **{action}** registration for the strand: **{strand_name}**?\n\nThis will prevent all new registrations, even if the strand is not full."
        else:
            warning_message = f"Are you sure you want to **{action}** registration for the strand: **{strand_name}**?\n\nNew students will be able to register until capacity (500) is reached."

        confirm = QMessageBox.question(self, f"Confirm {action.title()}",
                                       warning_message,
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if confirm == QMessageBox.StandardButton.Yes:
            success = self.controller.update_strand_lock_status_controller(strand_name, lock_state)

            if success:
                QMessageBox.information(self, "Success", f"Strand {strand_name} successfully {action}ed.")
                self.load_strand_status()
            else:
                QMessageBox.critical(self, "Error", f"Failed to {action} strand {strand_name}.")