# update_window.py (Placed in /Archivia/View)

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox, QLabel
from PyQt6.QtCore import QDate, Qt
from base_views import BaseFormWindow


class UpdateRegistrationWindow(BaseFormWindow):
    def __init__(self, parent, student_data, refresh_callback, student_controller_instance):
        super().__init__(parent, controller_instance=student_controller_instance,
                         title=f"Student Update: ID {student_data['id']}", width=1400, height=850)
        self.refresh_callback = refresh_callback
        self.student_data = student_data
        self.student_id = student_data['id']
        self.create_update_form()
        self.load_data()

    def create_update_form(self):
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
        submit_btn = QPushButton("UPDATE RECORD")
        submit_btn.setObjectName("accentButton")
        submit_btn.setFixedWidth(200)
        submit_btn.clicked.connect(self.submit_update)
        button_layout.addWidget(submit_btn)

        grid_layout = right_frame.layout()
        if grid_layout:
            grid_layout.addWidget(button_frame, 9, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(left_frame)
        main_layout.addWidget(right_frame)

    def load_data(self):
        birthdate_db = self.student_data.get('birthdate')

        if birthdate_db:
            qdate = QDate(birthdate_db.year, birthdate_db.month, birthdate_db.day)
            self.birthdate_entry.setDate(qdate)

        def set_entry_text(entry, value):
            if value and str(value) != 'None':
                entry.setText(str(value))

        set_entry_text(self.first_name_entry, self.student_data.get('first_name', ''))
        set_entry_text(self.middle_entry, self.student_data.get('middle_initial', ''))
        set_entry_text(self.surname_entry, self.student_data.get('surname', ''))
        set_entry_text(self.suffix_entry, self.student_data.get('suffix', ''))
        set_entry_text(self.age_entry, self.student_data.get('age', ''))
        set_entry_text(self.contact_entry, self.student_data.get('contact_number', ''))
        set_entry_text(self.email_entry, self.student_data.get('email', ''))
        set_entry_text(self.address_entry, self.student_data.get('address', ''))
        set_entry_text(self.guardian_entry, self.student_data.get('guardian_contact', ''))

        self.form137_check.setChecked(self.student_data.get('has_form137', False))
        self.birthcert_check.setChecked(self.student_data.get('has_birthcert', False))
        self.goodmorals_check.setChecked(self.student_data.get('has_goodmorals', False))

        index_strand = self.strand_dropdown.findText(self.student_data.get('strand', 'Strand'))
        if index_strand != -1: self.strand_dropdown.setCurrentIndex(index_strand)

        index_grade = self.grade_dropdown.findText(str(self.student_data.get('grade_level', 'Grade Level')))
        if index_grade != -1: self.grade_dropdown.setCurrentIndex(index_grade)

        # Load Gender
        gender_val = self.student_data.get('gender')
        if gender_val:
            self.gender_dropdown.setCurrentText(gender_val)

    def submit_update(self):
        raw_data = self.get_form_data()
        success, message = self.controller.update_student_record(self.student_id, raw_data)

        if success:
            QMessageBox.information(self, "Success", message)
            self.close()
            self.refresh_callback()
        else:
            QMessageBox.critical(self, "Error", message)