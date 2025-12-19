# reports_window.py (UPDATED VERSION with Comprehensive PDF Selection Logic)

import csv
import os
import sys
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QAbstractItemView, QPushButton, QMessageBox,
                             QFileDialog, QApplication, QDateEdit, QScrollArea,
                             QWidget, QCheckBox, QGroupBox)
from PyQt6.QtCore import Qt, QDate
from datetime import datetime
from fpdf import FPDF

from utils import QSS_STYLESHEET

#
# Import the comprehensive report generator
try:
    from comprehensive_report_generator import ArchiviaReportGenerator

    COMPREHENSIVE_AVAILABLE = True
except ImportError:
    COMPREHENSIVE_AVAILABLE = False
    print("Warning: comprehensive_report_generator.py not found. Advanced PDF features disabled.")


class ReportsWindow(QDialog):
    def __init__(self, parent, admin_controller_instance, student_controller_instance=None):
        super().__init__(parent)
        self.setWindowTitle("Archivia Analytics & Reports")
        self.setFixedSize(1100, 900)
        self.center_on_screen()
        self.setModal(True)
        self.controller = admin_controller_instance
        self.student_controller = student_controller_instance or admin_controller_instance.db
        self.setStyleSheet(QSS_STYLESHEET)

        self.expected_strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']

        self.setup_ui()
        self.load_report_data()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def setup_ui(self):
        main_layout = QVBoxLayout(self)

        # --- TITLE ---
        title = QLabel("System Reports and Analytics")
        title.setObjectName("h1Title")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        # --- DATE FILTER SECTION ---
        filter_frame = QFrame()
        filter_frame.setObjectName("card")
        filter_lay = QHBoxLayout(filter_frame)

        self.start_date = QDateEdit(calendarPopup=True)
        self.start_date.setDate(QDate.currentDate().addMonths(-1))
        self.end_date = QDateEdit(calendarPopup=True)
        self.end_date.setDate(QDate.currentDate())

        filter_lay.addWidget(QLabel("Date Range:"))
        filter_lay.addWidget(self.start_date)
        filter_lay.addWidget(QLabel("to"))
        filter_lay.addWidget(self.end_date)

        apply_btn = QPushButton("Apply Filter")
        apply_btn.setObjectName("secondaryButton")
        apply_btn.clicked.connect(self.load_report_data)
        filter_lay.addWidget(apply_btn)

        main_layout.addWidget(filter_frame)

        # --- METRIC CARDS ---
        metrics_layout = QHBoxLayout()
        self.total_card = self._create_metric_card("Total Registered", "0")
        self.doc_rate_card = self._create_metric_card("Doc Completion", "0%")
        self.top_staff_card = self._create_metric_card("Most Active Staff", "N/A")

        metrics_layout.addWidget(self.total_card)
        metrics_layout.addWidget(self.doc_rate_card)
        metrics_layout.addWidget(self.top_staff_card)
        main_layout.addLayout(metrics_layout)

        # --- TABLES AREA (Scrollable) ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_lay = QVBoxLayout(scroll_content)

        scroll_lay.addWidget(QLabel("Strand Enrollment Breakdown:", objectName="cardTitle"))
        self.strand_table = self._create_breakdown_table(["Strand", "Count"])
        scroll_lay.addWidget(self.strand_table)

        scroll_lay.addWidget(QLabel("Age Distribution:", objectName="cardTitle"))
        self.age_table = self._create_breakdown_table(["Age Range", "Total Students"])
        scroll_lay.addWidget(self.age_table)

        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        # --- EXPORT BUTTONS ---
        btn_lay = QVBoxLayout()

        quick_row = QHBoxLayout()
        csv_btn = QPushButton("EXPORT RAW DATA (CSV)")
        csv_btn.setObjectName("secondaryButton")
        csv_btn.clicked.connect(self.export_to_csv)
        quick_row.addWidget(csv_btn)

        simple_pdf_btn = QPushButton("QUICK SUMMARY (PDF)")
        simple_pdf_btn.setObjectName("secondaryButton")
        simple_pdf_btn.clicked.connect(self.export_to_pdf)
        quick_row.addWidget(simple_pdf_btn)
        btn_lay.addLayout(quick_row)

        # Comprehensive report section
        if COMPREHENSIVE_AVAILABLE:
            section_group = QGroupBox("Comprehensive Report Sections")
            section_layout = QVBoxLayout()

            sections_row1 = QHBoxLayout()
            self.section_executive = QCheckBox("Executive Summary")
            self.section_executive.setChecked(True)
            self.section_enrollment = QCheckBox("Enrollment Stats")
            self.section_enrollment.setChecked(True)
            self.section_documents = QCheckBox("Document Compliance")
            self.section_documents.setChecked(True)

            sections_row1.addWidget(self.section_executive)
            sections_row1.addWidget(self.section_enrollment)
            sections_row1.addWidget(self.section_documents)

            sections_row2 = QHBoxLayout()
            self.section_capacity = QCheckBox("Capacity Analysis")
            self.section_capacity.setChecked(True)
            self.section_staff = QCheckBox("Staff Performance")
            self.section_staff.setChecked(True)
            self.section_risk = QCheckBox("Risk Assessment")
            self.section_risk.setChecked(True)

            sections_row2.addWidget(self.section_capacity)
            sections_row2.addWidget(self.section_staff)
            sections_row2.addWidget(self.section_risk)

            sections_row3 = QHBoxLayout()
            self.section_recommendations = QCheckBox("Recommendations")
            self.section_recommendations.setChecked(True)
            sections_row3.addWidget(self.section_recommendations)
            sections_row3.addStretch()

            section_layout.addLayout(sections_row1)
            section_layout.addLayout(sections_row2)
            section_layout.addLayout(sections_row3)
            section_group.setLayout(section_layout)
            btn_lay.addWidget(section_group)

            comprehensive_pdf_btn = QPushButton("GENERATE COMPREHENSIVE REPORT (Professional PDF)")
            comprehensive_pdf_btn.setObjectName("accentButton")
            comprehensive_pdf_btn.setMinimumHeight(45)
            comprehensive_pdf_btn.clicked.connect(self.export_comprehensive_pdf)
            btn_lay.addWidget(comprehensive_pdf_btn)

        main_layout.addLayout(btn_lay)

    def _create_metric_card(self, title, value):
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        t_label = QLabel(title)
        t_label.setObjectName("cardDesc")
        v_label = QLabel(value)
        v_label.setObjectName("cardValue")
        v_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(t_label)
        lay.addWidget(v_label)
        return card

    def _create_breakdown_table(self, headers):
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        table.setFixedHeight(200)
        return table

    def load_report_data(self):
        s_date = self.start_date.date().toPyDate()
        e_date = self.end_date.date().toPyDate()

        metrics = self.controller.get_comprehensive_analytics(s_date, e_date)

        if not metrics or metrics.get("total_students") == 0:
            self.total_card.findChild(QLabel, "cardValue").setText("0")
            self.doc_rate_card.findChild(QLabel, "cardValue").setText("0%")
            self.top_staff_card.findChild(QLabel, "cardValue").setText("N/A")
            return

        self.total_card.findChild(QLabel, "cardValue").setText(str(metrics['total_students']))
        self.doc_rate_card.findChild(QLabel, "cardValue").setText(f"{metrics['doc_completion_rate']:.1f}%")

        staff_data = metrics['staff_activity']
        top_staff = max(staff_data, key=staff_data.get) if staff_data else "N/A"
        self.top_staff_card.findChild(QLabel, "cardValue").setText(top_staff)

        strand_counts = self.controller.get_strand_counts_df()
        self.strand_table.setRowCount(len(self.expected_strands))
        for row, strand in enumerate(self.expected_strands):
            count = strand_counts.get(strand, 0)
            self.strand_table.setItem(row, 0, QTableWidgetItem(strand))
            self.strand_table.setItem(row, 1, QTableWidgetItem(str(count)))

        age_dist = metrics['age_distribution']
        self.age_table.setRowCount(len(age_dist))
        for row, (age, count) in enumerate(sorted(age_dist.items())):
            self.age_table.setItem(row, 0, QTableWidgetItem(f"{age} Years Old"))
            self.age_table.setItem(row, 1, QTableWidgetItem(str(count)))

    def export_to_csv(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export CSV", "Archivia_Full_Report.csv", "CSV (*.csv)")
        if not file_path: return
        try:
            students = self.controller.db.get_all_students()
            if students:
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    headers = students[0].keys()
                    writer = csv.DictWriter(f, fieldnames=headers)
                    writer.writeheader()
                    writer.writerows(students)
                QMessageBox.information(self, "Success", "Full CSV Exported Successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"CSV Export failed: {e}")

    def export_to_pdf(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export PDF", "Archivia_Quick_Summary.pdf", "PDF (*.pdf)")
        if not file_path: return

        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_fill_color(251, 239, 215)
            pdf.rect(0, 0, 210, 65, 'F')
            logo_path = "ARCHIVIA.png"
            if os.path.exists(logo_path):
                pdf.image(logo_path, x=85, y=10, w=40)
                title_y = 52
            else:
                title_y = 20

            pdf.set_text_color(27, 29, 58)
            pdf.set_font("Arial", 'B', 22)
            pdf.set_xy(0, title_y)
            pdf.cell(210, 10, "ARCHIVIA MANAGEMENT SYSTEM", ln=True, align='C')
            pdf.set_font("Arial", size=10)
            pdf.cell(210, 10, f"Quick Summary | {datetime.now().strftime('%B %d, %Y')}", ln=True, align='C')
            pdf.ln(15)
            self._add_pdf_table(pdf, "Strand Enrollment Breakdown", self.strand_table)
            pdf.output(file_path)
            QMessageBox.information(self, "Success", "Quick Summary PDF Generated!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"PDF Export Failed: {e}")

    def export_comprehensive_pdf(self):
        """Logic to send checkbox states to the Comprehensive Generator"""
        if not COMPREHENSIVE_AVAILABLE:
            QMessageBox.warning(self, "Feature Unavailable", "Generator module not found.")
            return

        # 1. READ CHECKBOXES
        include_sections = []
        if self.section_executive.isChecked(): include_sections.append('executive_summary')
        if self.section_enrollment.isChecked(): include_sections.append('enrollment_stats')
        if self.section_documents.isChecked(): include_sections.append('document_compliance')
        if self.section_capacity.isChecked(): include_sections.append('capacity_analysis')
        if self.section_staff.isChecked(): include_sections.append('staff_performance')
        if self.section_risk.isChecked(): include_sections.append('risk_assessment')
        if self.section_recommendations.isChecked(): include_sections.append('recommendations')

        # 2. VALIDATE (Prevent empty PDF)
        if not include_sections:
            QMessageBox.warning(self, "Selection Error", "PDF EMPTY: PLEASE CHECK AT LEAST 1 in the checkboxes.")
            return

        file_path, _ = QFileDialog.getSaveFileName(self, "Export Comprehensive Report",
                                                   f"Archivia_Audit_{datetime.now().strftime('%Y%m%d')}.pdf",
                                                   "PDF (*.pdf)")
        if not file_path: return

        try:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            report_gen = ArchiviaReportGenerator(self.controller, self.student_controller)

            report_gen.generate_comprehensive_report(
                file_path,
                start_date=self.start_date.date().toPyDate(),
                end_date=self.end_date.date().toPyDate(),
                include_sections=include_sections
            )
            QApplication.restoreOverrideCursor()
            QMessageBox.information(self, "Success", f"Report saved to:\n{file_path}")
            self._open_pdf(file_path)

        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, "Error", f"Generation failed: {str(e)}")

    def _open_pdf(self, file_path):
        try:
            import subprocess
            if os.path.exists(file_path):
                if sys.platform == 'win32':
                    os.startfile(file_path)
                elif sys.platform == 'darwin':
                    subprocess.run(['open', file_path])
                else:
                    subprocess.run(['xdg-open', file_path])
        except Exception as e:
            QMessageBox.warning(self, "Cannot Open", f"File saved but couldn't open: {str(e)}")

    def _add_pdf_table(self, pdf, title, qt_table):
        pdf.set_font("Arial", 'B', 14)
        pdf.set_text_color(27, 29, 58)
        pdf.cell(190, 10, title, ln=True)
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(230, 224, 200)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(110, 8, qt_table.horizontalHeaderItem(0).text(), border=1, fill=True)
        pdf.cell(80, 8, qt_table.horizontalHeaderItem(1).text(), border=1, fill=True, ln=True)
        pdf.set_font("Arial", size=10)
        for i in range(qt_table.rowCount()):
            pdf.cell(110, 8, qt_table.item(i, 0).text(), border=1)
            pdf.cell(80, 8, qt_table.item(i, 1).text(), border=1, ln=True)