# view_records_window.py (Full Enhanced & Fixed Version)
import hashlib
from datetime import datetime
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
                             QAbstractItemView, QPushButton, QMessageBox,
                             QApplication, QComboBox)
from PyQt6.QtCore import Qt

from utils import QSS_STYLESHEET, generate_and_print_receipt_file
from update_window import UpdateRegistrationWindow


class ViewRecordsWindow(QDialog):
    def __init__(self, parent, student_controller_instance):
        super().__init__(parent)
        self.setWindowTitle("Archivia - Student Records Management")
        self.controller = student_controller_instance
        self.setFixedSize(1400, 750)
        self.center_on_screen()
        self.setModal(True)
        self.setStyleSheet(QSS_STYLESHEET)
        self.all_records_data = []

        self.create_table_view()
        self.load_records()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def create_table_view(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Student Records Management")
        title.setObjectName("h1Title")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addSpacing(10)

        # --- Filter Section ---
        filter_frame = QFrame(self)
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(15)

        filter_layout.addWidget(QLabel("Search:"))
        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("Name, ID, or Email...")
        self.search_entry.textChanged.connect(self.filter_records)
        filter_layout.addWidget(self.search_entry, stretch=2)

        filter_layout.addWidget(QLabel("Strand:"))
        self.strand_filter = QComboBox()
        self.strand_filter.addItems(["All Strands", "STEM", "ABM", "TVL", "GAS", "HUMSS", "Arts and Design"])
        self.strand_filter.currentTextChanged.connect(self.filter_records)
        filter_layout.addWidget(self.strand_filter, stretch=1)

        filter_layout.addWidget(QLabel("Grade:"))
        self.grade_filter = QComboBox()
        self.grade_filter.addItems(["All Grades", "11", "12"])
        self.grade_filter.currentTextChanged.connect(self.filter_records)
        filter_layout.addWidget(self.grade_filter, stretch=1)

        main_layout.addWidget(filter_frame)
        main_layout.addSpacing(10)

        # --- Table Section ---
        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setObjectName("QTableWidget")

        columns = ("ID", "First Name", "M.I.", "Surname", "Suffix",
                   "Age", "Gender", "Birthdate", "Contact", "Strand", "Email", "Grade",
                   "Guardian #", "F137", "PSA", "Good Moral",
                   "Reg. Date", "Address")

        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)

        h_header = self.table.horizontalHeader()
        h_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        h_header.setSectionResizeMode(17, QHeaderView.ResizeMode.Stretch)

        main_layout.addWidget(self.table)
        main_layout.addSpacing(20)

        # --- Control Buttons ---
        control_frame = QFrame(self)
        control_layout = QHBoxLayout(control_frame)

        update_btn = QPushButton("UPDATE SELECTED")
        update_btn.setObjectName("accentButton")
        update_btn.clicked.connect(self.open_update_window)

        delete_btn = QPushButton("DELETE SELECTED")
        delete_btn.setObjectName("deleteButton")
        delete_btn.clicked.connect(self.delete_record)

        print_btn = QPushButton("PRINT OFFICIAL RECEIPT")
        print_btn.setObjectName("secondaryButton")
        print_btn.clicked.connect(self.print_selected_record)

        refresh_btn = QPushButton("REFRESH / CLEAR")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self.refresh_records)

        control_layout.addWidget(update_btn)
        control_layout.addWidget(delete_btn)
        control_layout.addWidget(print_btn)
        control_layout.addStretch()
        control_layout.addWidget(refresh_btn)
        main_layout.addWidget(control_frame)

    def load_records(self):
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.table.setRowCount(0)
            self.all_records_data = []
            students = self.controller.get_all_students()

            for student in students:
                bday = student.get('birthdate')
                if bday and isinstance(bday, (datetime, object)):
                    try:
                        bday = bday.strftime("%m/%d/%Y")
                    except:
                        bday = str(bday)

                reg_dt = student.get('registration_date')
                if reg_dt and isinstance(reg_dt, (datetime, object)):
                    try:
                        reg_dt = reg_dt.strftime("%Y-%m-%d")
                    except:
                        reg_dt = str(reg_dt)

                f137_icon = "✅" if student.get('has_form137') else "❌"
                psa_icon = "✅" if student.get('has_birthcert') else "❌"
                gm_icon = "✅" if student.get('has_goodmorals') else "❌"

                values = (
                    str(student.get('id', '')),
                    student.get('first_name', ''),
                    student.get('middle_initial', '') or '',
                    student.get('surname', ''),
                    student.get('suffix', '') or '',
                    str(student.get('age', '')),
                    student.get('gender', ''),
                    bday,
                    student.get('contact_number', ''),
                    student.get('strand', ''),
                    student.get('email', ''),
                    str(student.get('grade_level', '')),
                    student.get('guardian_contact', ''),
                    f137_icon, psa_icon, gm_icon,
                    reg_dt,
                    student.get('address', '')
                )

                self.all_records_data.append({
                    'data': student,
                    'search_text': ' '.join(map(str, values)).lower(),
                    'strand': student.get('strand', ''),
                    'grade': str(student.get('grade_level', '')),
                    'display_values': values
                })

            self.apply_ui_filter(self.all_records_data)
        finally:
            QApplication.restoreOverrideCursor()

    def filter_records(self):
        query = self.search_entry.text().lower()
        strand = self.strand_filter.currentText()
        grade = self.grade_filter.currentText()

        filtered = []
        for r in self.all_records_data:
            match_t = query in r['search_text']
            match_s = (strand == "All Strands" or r['strand'] == strand)
            match_g = (grade == "All Grades" or r['grade'] == grade)

            if match_t and match_s and match_g:
                filtered.append(r)

        self.apply_ui_filter(filtered)

    def apply_ui_filter(self, records_list):
        self.table.setRowCount(len(records_list))
        for row, r in enumerate(records_list):
            for col, val in enumerate(r['display_values']):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col in [13, 14, 15]:
                    item.setForeground(Qt.GlobalColor.red if "❌" in val else Qt.GlobalColor.darkGreen)
                self.table.setItem(row, col, item)

    def refresh_records(self):
        self.search_entry.clear()
        self.strand_filter.setCurrentIndex(0)
        self.grade_filter.setCurrentIndex(0)
        self.load_records()

    def get_selected_student_data(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Selection Error", "Please select a student record first.")
            return None, None
        row = selected[0].row()
        sid = self.table.item(row, 0).text()
        origin = next((r['data'] for r in self.all_records_data if str(r['data'].get('id')) == sid), None)
        return sid, origin

    def generate_receipt_text(self, student_data):
        """FIXED: Comprehensive high-fidelity ASCII receipt with crash prevention."""

        # 1. FIX: Safe Date Handling
        reg_dt = student_data.get('registration_date')
        if not isinstance(reg_dt, datetime):
            try:
                reg_dt = datetime.strptime(str(reg_dt), "%Y-%m-%d %H:%M:%S")
            except:
                reg_dt = datetime.now()

        # 2. FIX: Safe User Context (Staff ID/Name)
        staff_user = getattr(self.controller, 'current_user', {}) or {}
        staff_id = str(staff_user.get('id', 'SYSTEM'))
        staff_name = str(staff_user.get('username', 'Admin'))
        staff_type = str(staff_user.get('type', 'Staff'))

        # 3. FIX: Safe Integer ID for formatting
        try:
            raw_id = int(student_data.get('id', 0))
        except (ValueError, TypeError):
            raw_id = 0

        transaction_id = f"ARC-{raw_id:05d}-{reg_dt.strftime('%y%m%d%H%M')}"
        verification_string = f"{transaction_id}{raw_id}{staff_id}{reg_dt.isoformat()}"
        verification_hash = hashlib.md5(verification_string.encode()).hexdigest()[:12].upper()

        current_year = datetime.now().year
        academic_year = f"{current_year}-{current_year + 1}" if datetime.now().month >= 8 else f"{current_year - 1}-{current_year}"

        # 4. Information Formatting
        full_name = f"{student_data.get('surname', '')}, {student_data.get('first_name', '')} {student_data.get('middle_initial') or ''} {student_data.get('suffix') or ''}".upper().strip()

        bday = student_data.get('birthdate')
        if isinstance(bday, datetime):
            bday_str = bday.strftime("%B %d, %Y")
        else:
            bday_str = str(bday or "N/A")

        # 5. Document Verification Status
        f137 = bool(student_data.get('has_form137'))
        bcert = bool(student_data.get('has_birthcert'))
        gmoral = bool(student_data.get('has_goodmorals'))

        form137_status = "✓ VERIFIED" if f137 else "✗ PENDING"
        bcert_status = "✓ VERIFIED" if bcert else "✗ PENDING"
        gmoral_status = "✓ VERIFIED" if gmoral else "✗ PENDING"

        docs_submitted = sum([f137, bcert, gmoral])
        doc_completion = (docs_submitted / 3) * 100

        return f"""
╔══════════════════════════════════════════════════════╗
║                 ARCHIVIA ENROLLMENT                  ║
║           OFFICIAL REGISTRATION RECEIPT              ║
║              WITH PROOF OF EVIDENCE                  ║
╚══════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                  TRANSACTION DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TRANSACTION ID:      {transaction_id}
VERIFICATION CODE:   {verification_hash}
STUDENT ID:          {raw_id:05d}

DATE ISSUED:         {reg_dt.strftime("%B %d, %Y")}
TIME ISSUED:         {reg_dt.strftime("%I:%M:%S %p")}
ACADEMIC YEAR:       {academic_year}
SEMESTER:            First Semester

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                  STUDENT INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

FULL NAME:           {full_name}
DATE OF BIRTH:       {bday_str}
AGE:                 {student_data.get('age', 'N/A')} years old
GENDER:              {student_data.get('gender', 'N/A')}

CONTACT NUMBER:      {student_data.get('contact_number', 'N/A')}
EMAIL ADDRESS:       {student_data.get('email', 'N/A')}
GUARDIAN CONTACT:    {student_data.get('guardian_contact', 'N/A')}

RESIDENTIAL ADDRESS:
{student_data.get('address', 'Not specified')}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                ENROLLMENT INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STRAND:              {student_data.get('strand', 'N/A')}
GRADE LEVEL:         Grade {student_data.get('grade_level', 'N/A')}
REGISTRATION DATE:   {reg_dt.strftime("%B %d, %Y")}
REGISTRATION TIME:   {reg_dt.strftime("%I:%M %p")}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            DOCUMENT VERIFICATION STATUS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[{form137_status}]  Form 137 (SF10 - School Form)
                    Scholastic Record

[{bcert_status}]  PSA Birth Certificate
                    National Statistics Office

[{gmoral_status}]  Certificate of Good Moral Character
                    From Previous School

DOCUMENT COMPLETION:  {doc_completion:.0f}% ({docs_submitted}/3 documents)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
              STAFF VERIFICATION & PROOF
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PROCESSED BY:        {staff_name}
STAFF ID:            {staff_id}
POSITION:            {staff_type}
AUTHENTICATION:      VERIFIED

DIGITAL SIGNATURE:   {verification_hash}

I hereby certify that the information above has been
verified and recorded in the Archivia Student Management
System. This document serves as official proof of the
student's enrollment transaction.


_________________________________
Authorized Staff Signature
{staff_name} (ID: {staff_id})


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                  IMPORTANT NOTICES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  LEGAL DISCLAIMER:
This receipt is an official document and serves as proof
of enrollment in Archivia Student Management System.
Alteration, duplication, or unauthorized use of this
document is strictly prohibited and punishable by law.

📋 DOCUMENT SUBMISSION:
Students with pending documents (marked with ✗) must
submit the required papers within 30 days from the date
of enrollment to complete the registration process.

🔐 VERIFICATION:
This receipt can be verified using the Transaction ID and
Verification Code at the Registrar's Office.

📞 FOR INQUIRIES:
Contact the Registrar's Office during business hours.
Keep this receipt for your records and future reference.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

RECEIPT GENERATED: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
SYSTEM VERSION: Archivia v1.0 | Secure Authentication

THIS IS AN OFFICIAL COMPUTER-GENERATED DOCUMENT.
NO SIGNATURE REQUIRED IF PRINTED WITH VERIFICATION CODE.

╔══════════════════════════════════════════════════════╗
║  THANK YOU FOR USING ARCHIVIA MANAGEMENT SYSTEM      ║
╚══════════════════════════════════════════════════════╝
    """

    def print_selected_record(self):
        _, data = self.get_selected_student_data()
        if data:
            receipt = self.generate_receipt_text(data)
            generate_and_print_receipt_file(receipt, self)

    def delete_record(self):
        sid, _ = self.get_selected_student_data()
        if not sid: return
        conf = QMessageBox.question(self, "Confirm Delete", f"Delete student ID {sid}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if conf == QMessageBox.StandardButton.Yes:
            if self.controller.delete_student(sid):
                QMessageBox.information(self, "Success", "Record deleted.")
                self.refresh_records()

    def open_update_window(self):
        _, data = self.get_selected_student_data()
        if data:
            UpdateRegistrationWindow(self, data, self.refresh_records, self.controller).exec()