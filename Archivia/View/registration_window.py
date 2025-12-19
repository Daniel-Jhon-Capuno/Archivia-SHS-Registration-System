# registration_window.py (Placed in /Archivia/View)

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox, QLabel
from PyQt6.QtCore import Qt
from base_views import BaseFormWindow

class RegistrationWindow(BaseFormWindow):
    def __init__(self, parent, student_controller_instance):
        super().__init__(parent, controller_instance=student_controller_instance,
                         title="Student Registration: New Record", width=1400, height=850)
        self.parent_dashboard = parent
        self.create_registration_form()

    def create_registration_form(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(30)

        left_frame = QFrame(self)
        left_frame.setObjectName("contentWidget")
        left_layout = QVBoxLayout(left_frame)
        self.logo_label = QLabel()
        self.load_logo()
        left_layout.addWidget(self.logo_label, alignment=Qt.AlignmentFlag.AlignCenter)

        right_frame = QFrame(self)
        right_frame.setObjectName("loginFrame")

        self.setup_form_fields(right_frame)

        self.strand_dropdown.addItems(["Strand", "STEM", "ABM", "TVL", "GAS", "HUMSS", "Arts and Design"])
        self.strand_dropdown.setCurrentIndex(0)
        self.grade_dropdown.addItems(["Grade Level", "11", "12"])
        self.grade_dropdown.setCurrentIndex(0)

        button_frame = QFrame(right_frame)
        button_layout = QHBoxLayout(button_frame)
        button_layout.setContentsMargins(0, 0, 0, 0)

        submit_btn = QPushButton("Submit")
        submit_btn.setObjectName("accentButton")
        submit_btn.setFixedWidth(200)
        submit_btn.clicked.connect(self.submit_registration)
        button_layout.addWidget(submit_btn)

        grid_layout = right_frame.layout()
        if grid_layout:
            grid_layout.addWidget(button_frame, 9, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(left_frame)
        main_layout.addWidget(right_frame)

    def submit_registration(self):
        raw_data = self.get_form_data()
        success, result_data = self.controller.register_student(raw_data)

        if success:
            QMessageBox.information(self, "Success", "Student registered successfully.")
            self.close()
        else:
            QMessageBox.critical(self, "Error", result_data)