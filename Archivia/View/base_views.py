# base_views.py

import os
from datetime import datetime
from PyQt6.QtWidgets import (QDialog, QApplication, QGridLayout, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit, QComboBox,
                             QFrame, QCheckBox, QDateEdit, QWidget)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QPixmap
from utils import QSS_STYLESHEET


class BaseFormWindow(QDialog):
    """
    Base Class for Registration and Update Windows.
    Contains all the UI setup logic to prevent code duplication.
    """

    def __init__(self, parent=None, controller_instance=None, title="Form", width=1400, height=850):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(width, height)
        self.controller = controller_instance
        self.setStyleSheet(QSS_STYLESHEET)

        # --- Initialize Widgets ---
        self.first_name_entry = QLineEdit()
        self.middle_entry = QLineEdit()
        self.surname_entry = QLineEdit()
        self.suffix_entry = QLineEdit()

        # Birthdate with Calendar Popup
        self.birthdate_entry = QDateEdit()
        self.birthdate_entry.setDisplayFormat("MM/dd/yyyy")
        self.birthdate_entry.setDate(QDate(2000, 1, 1))
        self.birthdate_entry.setCalendarPopup(True)
        # Connect date change to auto-calculator
        self.birthdate_entry.dateChanged.connect(self.calculate_age_realtime)

        # Auto-calculated Age (Read Only)
        self.age_entry = QLineEdit()
        self.age_entry.setPlaceholderText("Auto")
        self.age_entry.setReadOnly(True)
        self.age_entry.setFixedWidth(60)
        self.age_entry.setStyleSheet("background-color: #E6E0C8; color: #1B1D3A;")

        # Gender Dropdown (Added Field)
        self.gender_dropdown = QComboBox()
        self.gender_dropdown.addItems(["Select Gender", "Male", "Female", "Prefer not to say"])

        self.contact_entry = QLineEdit()
        self.email_entry = QLineEdit()
        self.strand_dropdown = QComboBox()
        self.grade_dropdown = QComboBox()
        self.address_entry = QLineEdit()
        self.guardian_entry = QLineEdit()  # Guardian Contact Field

        # Document Checkboxes
        self.form137_check = QCheckBox()
        self.birthcert_check = QCheckBox()
        self.goodmorals_check = QCheckBox()

        self.logo_label = QLabel()
        self.setModal(True)
        self.center_on_screen()

    def calculate_age_realtime(self, qdate):
        """
        Calculates age based on the selected date in birthdate_entry.
        Updates the age_entry field automatically.
        """
        today = QDate.currentDate()
        age = today.year() - qdate.year()
        # Adjust if birthday hasn't happened yet this year
        if today.month() < qdate.month() or (today.month() == qdate.month() and today.day() < qdate.day()):
            age -= 1
        self.age_entry.setText(str(max(0, age)))

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def load_logo(self):
        """Loads the Archivia logo if available, else text."""
        if os.path.exists("ARCHIVIA.png"):
            pixmap = QPixmap("ARCHIVIA.png")
            pixmap = pixmap.scaled(350, 350, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)
            self.logo_label.setPixmap(pixmap)
        else:
            self.logo_label.setText("ARCHIVIA")
            self.logo_label.setFont(QFont("Georgia", 32, QFont.Weight.Bold))

    def setup_form_fields(self, right_frame):
        """
        Arranges all form fields into a nice Grid Layout.
        Includes labels and input widgets.
        """
        grid = QGridLayout(right_frame)
        grid.setContentsMargins(40, 40, 40, 40)
        grid.setHorizontalSpacing(30)
        grid.setVerticalSpacing(10)
        r = 0

        # Helper to create a vertical block (Label top, Input bottom)
        def create_field(label, widget, ph=None):
            w = QWidget()
            vl = QVBoxLayout(w)
            vl.setContentsMargins(0, 0, 0, 0)
            vl.setSpacing(2)
            lbl = QLabel(label)
            lbl.setFont(QFont("Segoe UI", 10))
            vl.addWidget(lbl)
            if ph and hasattr(widget, 'setPlaceholderText'): widget.setPlaceholderText(ph)
            vl.addWidget(widget)
            return w

        # Form Title
        title = QLabel(self.windowTitle().split(':')[-1].strip())
        title.setObjectName("h1Title")
        grid.addWidget(title, r, 0, 1, 4, alignment=Qt.AlignmentFlag.AlignLeft)
        r += 1

        # Section Headers
        p_lbl = QLabel("Personal Information")
        p_lbl.setFont(QFont("Georgia", 16, QFont.Weight.Bold))
        grid.addWidget(p_lbl, r, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignLeft)

        d_lbl = QLabel("Documents")
        d_lbl.setFont(QFont("Georgia", 16, QFont.Weight.Bold))
        grid.addWidget(d_lbl, r, 3, 1, 1, alignment=Qt.AlignmentFlag.AlignLeft)
        r += 1

        # Row 1: Name
        grid.addWidget(create_field("First Name", self.first_name_entry), r, 0)
        grid.addWidget(create_field("Middle Initial", self.middle_entry), r, 1)
        self.form137_check.setText("Form 137 (SF10)")
        grid.addWidget(self.form137_check, r, 3)
        r += 1

        # Row 2: Name cont.
        grid.addWidget(create_field("Surname", self.surname_entry), r, 0)
        grid.addWidget(create_field("Suffix", self.suffix_entry), r, 1)
        self.birthcert_check.setText("PSA Birth Certificate")
        grid.addWidget(self.birthcert_check, r, 3)
        r += 1

        # Row 3: Birthdate & Age/Gender (Composite Field)
        grid.addWidget(create_field("Birthdate", self.birthdate_entry), r, 0)

        # Combine Age and Gender into one visual block next to Birthdate
        ag_lay = QHBoxLayout()
        ag_lay.addWidget(self.age_entry)
        ag_lay.addWidget(self.gender_dropdown)
        ag_container = QWidget()
        ag_v = QVBoxLayout(ag_container)
        ag_v.setContentsMargins(0, 0, 0, 0)
        ag_v.setSpacing(2)
        ag_v.addWidget(QLabel("Age / Gender"))
        ag_v.addLayout(ag_lay)
        grid.addWidget(ag_container, r, 1)

        self.goodmorals_check.setText("Certificate of Good Moral")
        grid.addWidget(self.goodmorals_check, r, 3)
        r += 1

        # Row 4: Contact & Strand
        grid.addWidget(create_field("Contact No.", self.contact_entry), r, 0)
        grid.addWidget(create_field("Strand", self.strand_dropdown), r, 1)
        r += 1

        # Row 5: Email & Grade
        grid.addWidget(create_field("Email", self.email_entry), r, 0)
        grid.addWidget(create_field("Grade Level", self.grade_dropdown), r, 1)
        r += 1

        # Row 6: Address & Guardian
        grid.addWidget(create_field("Address", self.address_entry), r, 0)
        grid.addWidget(create_field("Guardian Contact", self.guardian_entry), r, 1)
        r += 1

        # Push everything up
        grid.setRowStretch(r, 1)

    def get_form_data(self):
        """
        Extracts all data from UI widgets into a standardized Dictionary.
        This dictionary is passed to the Controller.
        """
        return {
            'first_name': self.first_name_entry.text(),
            'middle_initial': self.middle_entry.text(),
            'surname': self.surname_entry.text(),
            'suffix': self.suffix_entry.text(),
            'birthdate': self.birthdate_entry.date().toString("MM/dd/yyyy"),
            'age': self.age_entry.text(),
            'gender': self.gender_dropdown.currentText(),  # Capture Gender
            'contact': self.contact_entry.text(),
            'strand': self.strand_dropdown.currentText(),
            'email': self.email_entry.text(),
            'grade': self.grade_dropdown.currentText(),
            'address': self.address_entry.text(),
            'guardian_contact': self.guardian_entry.text(),
            'has_form137': self.form137_check.isChecked(),
            'has_birthcert': self.birthcert_check.isChecked(),
            'has_goodmorals': self.goodmorals_check.isChecked()
        }