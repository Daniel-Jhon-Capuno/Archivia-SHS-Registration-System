# manage_users_window.py (Placed in /Archivia/View)

from PyQt6.QtWidgets import (QDialog, QFrame, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QComboBox, QPushButton, QMessageBox,
                             QApplication, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from PyQt6.QtCore import Qt
from utils import QSS_STYLESHEET


class ManageUsersWindow(QDialog):
    def __init__(self, parent, user_controller_instance):
        super().__init__(parent)
        self.setWindowTitle("User Management System")
        self.setFixedSize(1050, 650)
        self.controller = user_controller_instance
        self.setStyleSheet(QSS_STYLESHEET)
        self.selected_user_id = None
        self.setup_ui()
        self.load_users()
        self.center_on_screen()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # --- LEFT PANEL: User Table ---
        table_frame = QFrame()
        table_layout = QVBoxLayout(table_frame)

        table_title = QLabel("System Users")
        table_title.setObjectName("h1Title")
        table_layout.addWidget(table_title)

        self.user_table = QTableWidget()
        self.user_table.setColumnCount(3)
        self.user_table.setHorizontalHeaderLabels(["ID", "Username", "User Type"])
        self.user_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.user_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.user_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.user_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.user_table.itemSelectionChanged.connect(self.on_user_selected)
        table_layout.addWidget(self.user_table)

        # --- RIGHT PANEL: Management Form ---
        form_frame = QFrame()
        form_frame.setObjectName("loginFrame")
        form_frame.setFixedWidth(400)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(20, 20, 20, 20)
        form_layout.setSpacing(15)

        self.form_title = QLabel("Create Account")
        self.form_title.setObjectName("h1Title")
        form_layout.addWidget(self.form_title)

        form_layout.addWidget(QLabel("Username"))
        self.username_entry = QLineEdit()
        form_layout.addWidget(self.username_entry)

        form_layout.addWidget(QLabel("Password"))
        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.password_entry)

        (
        )

        form_layout.addWidget(QLabel("Role"))
        self.user_type_dropdown = QComboBox()
        self.user_type_dropdown.addItems(["Select Role", "Admin", "Staff"])
        form_layout.addWidget(self.user_type_dropdown)

        form_layout.addSpacing(10)

        # Action Buttons
        self.save_btn = QPushButton("CREATE USER")
        self.save_btn.setObjectName("accentButton")
        self.save_btn.clicked.connect(self.handle_save)
        form_layout.addWidget(self.save_btn)

        self.delete_btn = QPushButton("DELETE USER")
        self.delete_btn.setObjectName("deleteButton")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self.handle_delete)
        form_layout.addWidget(self.delete_btn)

        self.clear_btn = QPushButton("CLEAR / REFRESH")
        self.clear_btn.setObjectName("secondaryButton")
        self.clear_btn.clicked.connect(self.clear_form)
        form_layout.addWidget(self.clear_btn)

        form_layout.addStretch()

        main_layout.addWidget(table_frame, stretch=2)
        main_layout.addWidget(form_frame, stretch=1)

    def load_users(self):
        """Refreshes the table with data from the database."""
        users = self.controller.get_all_users()
        self.user_table.setRowCount(len(users))
        for row, user in enumerate(users):
            self.user_table.setItem(row, 0, QTableWidgetItem(str(user['id'])))
            self.user_table.setItem(row, 1, QTableWidgetItem(user['username']))
            self.user_table.setItem(row, 2, QTableWidgetItem(user['user_type']))

    def on_user_selected(self):
        """Populates the form when a row is clicked."""
        selected_rows = self.user_table.selectedItems()
        if not selected_rows:
            return

        # Map selected data to form
        self.selected_user_id = selected_rows[0].text()
        self.username_entry.setText(selected_rows[1].text())
        self.user_type_dropdown.setCurrentText(selected_rows[2].text())

        # Change UI to 'Edit Mode'
        self.form_title.setText("Edit Account")
        self.save_btn.setText("UPDATE USER")
        self.delete_btn.setEnabled(True)
        self.password_entry.clear()
        self.password_entry.setPlaceholderText("(Leave blank to keep current password)")

    def clear_form(self):
        """Resets the form to 'Create Mode'."""
        self.selected_user_id = None
        self.username_entry.clear()
        self.password_entry.clear()
        self.password_entry.setPlaceholderText("")
        self.user_type_dropdown.setCurrentIndex(0)
        self.form_title.setText("Create Account")
        self.save_btn.setText("CREATE USER")
        self.delete_btn.setEnabled(False)
        self.user_table.clearSelection()
        self.load_users()

    def handle_save(self):
        username = self.username_entry.text()
        password = self.password_entry.text()
        utype = self.user_type_dropdown.currentText()

        if utype == "Select Role":
            QMessageBox.warning(self, "Validation", "Please select a user role.")
            return

        if self.selected_user_id:  # We are in EDIT mode
            # Allow empty password in edit mode (keeps existing password)
            if not username:
                QMessageBox.warning(self, "Validation", "Username cannot be empty.")
                return
            success, msg = self.controller.update_user(self.selected_user_id, username, password, utype)
        else:  # We are in CREATE mode
            if not username or not password:
                QMessageBox.warning(self, "Validation", "Username and Password are required.")
                return
            success, msg = self.controller.register_new_user(username, password, utype)

        if success:
            QMessageBox.information(self, "Success", msg)
            self.clear_form()
        else:
            QMessageBox.critical(self, "Error", msg)

    def handle_delete(self):
        if not self.selected_user_id:
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Delete user '{self.username_entry.text()}'?\nThis cannot be undone.",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if confirm == QMessageBox.StandardButton.Yes:
            success, msg = self.controller.delete_user(self.selected_user_id)
            if success:
                QMessageBox.information(self, "Success", msg)
                self.clear_form()
            else:
                QMessageBox.critical(self, "Error", msg)