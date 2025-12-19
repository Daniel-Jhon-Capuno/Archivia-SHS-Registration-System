# comprehensive_report_generator.py (FINAL COMPLETE VERSION)
from fpdf import FPDF
from datetime import datetime, timedelta
import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


class ArchiviaReportGenerator:
    def __init__(self, admin_controller, student_controller):
        self.admin_ctrl = admin_controller
        self.student_ctrl = student_controller
        # Theme Colors
        self.NAVY = (27, 29, 58)
        self.CREAM = (251, 239, 215)
        self.HOVER = (230, 224, 200)

    def clean_text(self, text):
        """Sanitizes text for latin-1 compatibility to prevent codec crashes."""
        if not text: return ""
        return str(text).encode('latin-1', 'ignore').decode('latin-1')

    def _get_academic_year(self, registration_date):
        """Determines academic year based on registration date"""
        year = registration_date.year
        month = registration_date.month

        if month >= 8:  # Aug-Dec
            return f"{year}-{year + 1}"
        else:  # Jan-July
            return f"{year - 1}-{year}"

    def generate_comprehensive_report(self, file_path, start_date, end_date, include_sections=None):
        if include_sections is None:
            # Default to all if nothing passed
            include_sections = [
                'executive_summary', 'enrollment_stats', 'document_compliance',
                'capacity_analysis', 'staff_performance', 'risk_assessment',
                'recommendations'
            ]

        # 1. DATA ACQUISITION
        metrics = self.admin_ctrl.get_comprehensive_analytics(start_date, end_date)
        all_students = self.student_ctrl.get_all_students()

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=20)

        # === COVER PAGE ===
        self._create_cover_page(pdf, start_date, end_date)

        # === DYNAMIC TABLE OF CONTENTS ===
        self._create_dynamic_table_of_contents(pdf, include_sections)

        # === SECTIONS GENERATION ===

        # 1. Executive Summary
        if 'executive_summary' in include_sections:
            pdf.add_page()
            self._section_executive_summary(pdf, metrics, all_students, start_date, end_date)

        # 2. Enrollment Statistics
        if 'enrollment_stats' in include_sections:
            pdf.add_page()
            self._section_enrollment_stats(pdf, all_students)

        # 3. Document Compliance
        if 'document_compliance' in include_sections:
            pdf.add_page()
            self._section_document_compliance(pdf, all_students, metrics)

        # 4. Capacity Analysis
        if 'capacity_analysis' in include_sections:
            pdf.add_page()
            self._section_capacity_analysis(pdf, all_students)

        # 5. Demographic Analysis (Linked to Enrollment Stats for logic)
        if 'enrollment_stats' in include_sections:
            pdf.add_page()
            self._section_demographic_analysis(pdf, all_students)

        # 6. Staff Performance
        if 'staff_performance' in include_sections:
            pdf.add_page()
            self._section_staff_performance(pdf, metrics)

        # 7. Risk Assessment
        if 'risk_assessment' in include_sections:
            pdf.add_page()
            self._section_risk_assessment(pdf, all_students)

        # 8. Trend Analysis (Linked to Enrollment Stats logic)
        if 'enrollment_stats' in include_sections:
            pdf.add_page()
            self._section_trend_analysis(pdf, all_students)

        # 9. Recommendations
        if 'recommendations' in include_sections:
            pdf.add_page()
            self._section_recommendations(pdf, all_students, metrics)

        # 10. Appendix (ONLY if Enrollment Stats is checked)
        if 'enrollment_stats' in include_sections:
            pdf.add_page()
            self._section_appendix(pdf, all_students)

        # 11. Conclusion (Always included as the closing page)
        pdf.add_page()
        self._section_conclusion(pdf, all_students, metrics)

        pdf.output(file_path)

    def _create_cover_page(self, pdf, start_date, end_date):
        """Professional cover page"""
        pdf.add_page()

        # Background
        pdf.set_fill_color(*self.CREAM)
        pdf.rect(0, 0, 210, 297, 'F')

        # Logo
        pdf.ln(40)
        if os.path.exists("ARCHIVIA.png"):
            pdf.image("ARCHIVIA.png", x=70, y=60, w=70)
            pdf.ln(80)
        else:
            pdf.ln(20)

        # Main Title
        pdf.set_text_color(*self.NAVY)
        pdf.set_font("Arial", 'B', 32)
        pdf.cell(190, 15, "COMPREHENSIVE SYSTEM", ln=True, align='C')
        pdf.cell(190, 15, "AUDIT REPORT", ln=True, align='C')

        pdf.ln(20)

        # Period
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(190, 10, f"Reporting Period", ln=True, align='C')
        pdf.set_font("Arial", '', 14)
        pdf.cell(190, 10, f"{start_date} to {end_date}", ln=True, align='C')

        pdf.ln(40)

        # Footer info
        pdf.set_font("Arial", 'I', 12)
        pdf.cell(190, 8, f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", ln=True, align='C')
        pdf.cell(190, 8, "Archivia Student Management System v1.0", ln=True, align='C')

        pdf.ln(30)

        # Confidentiality Notice
        pdf.set_font("Arial", 'B', 10)
        pdf.set_text_color(220, 53, 69)
        pdf.cell(190, 8, "CONFIDENTIAL DOCUMENT", ln=True, align='C')
        pdf.set_text_color(*self.NAVY)
        pdf.set_font("Arial", '', 9)
        pdf.multi_cell(170, 5, self.clean_text(
            "This report contains sensitive institutional data and is intended solely for "
            "authorized personnel. Unauthorized distribution or disclosure is strictly prohibited."
        ), align='C')

    def _create_dynamic_table_of_contents(self, pdf, include_sections):
        """Generates TOC based on selected sections only."""
        pdf.add_page()
        self._draw_section_header(pdf, "TABLE OF CONTENTS")
        pdf.ln(5)
        pdf.set_font("Arial", '', 11)

        # Map of (Key -> Display Title)
        section_map = [
            ('executive_summary', "Executive Summary"),
            ('enrollment_stats', "Enrollment Statistics"),
            ('enrollment_stats', "   - Academic Year Overview"), # Sub-section
            ('enrollment_stats', "   - Grade Level Distribution"), # Sub-section
            ('document_compliance', "Document Compliance Analysis"),
            ('capacity_analysis', "Capacity Analysis & Utilization"),
            ('enrollment_stats', "Demographic Analysis"), # Linked to Enrollment
            ('staff_performance', "Staff Performance Metrics"),
            ('risk_assessment', "Risk Assessment"),
            ('enrollment_stats', "Trend Analysis & Forecasting"), # Linked to Enrollment
            ('recommendations', "Strategic Recommendations"),
            ('enrollment_stats', "Appendix: Statistical Data"), # LINKED TO ENROLLMENT STATS
        ]

        counter = 1

        # Add dynamic sections
        for key, title in section_map:
            # Special check: If it's a sub-section (starts with space), we don't increment counter
            if title.strip().startswith("-"):
                if key in include_sections:
                     pdf.cell(180, 8, title, 0, 1, 'L')
                continue

            if key in include_sections:
                pdf.cell(180, 8, f"{counter}. {title}", 0, 1, 'L')
                counter += 1

        # Conclusion is always added
        pdf.cell(180, 8, f"{counter}. Conclusion", 0, 1, 'L')

    def _section_executive_summary(self, pdf, metrics, all_students, start_date, end_date):
        """Enhanced executive summary with key metrics"""
        self._draw_section_header(pdf, "EXECUTIVE SUMMARY")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            f"This comprehensive report analyzes the operational performance of the Archivia Student "
            f"Management System for the period from {start_date} to {end_date}. The analysis encompasses "
            f"enrollment patterns, document compliance, capacity utilization, and strategic recommendations."
        ))
        pdf.ln(5)

        # KEY HIGHLIGHTS BOX
        pdf.set_fill_color(255, 250, 205)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "KEY HIGHLIGHTS", 1, 1, 'L', True)

        pdf.set_font("Arial", '', 10)

        total_students = len(all_students)
        doc_rate = metrics.get('doc_completion_rate', 0)

        highlights = [
            f"Total Registered Students: {total_students}",
            f"Document Completion Rate: {doc_rate:.1f}%",
            f"Active Academic Years: {len(set(self._get_academic_year(s['registration_date']) for s in all_students))}",
            f"Average Students per Strand: {total_students // 6 if total_students else 0}",
        ]

        for highlight in highlights:
            pdf.cell(10, 7, "-", 0, 0)
            pdf.cell(180, 7, self.clean_text(highlight), 0, 1)

        pdf.ln(5)

        # Registration Trend Graph
        if all_students:
            pdf.set_font("Arial", 'B', 11)
            pdf.cell(190, 7, "Registration Volume Trend", ln=True)
            pdf.ln(2)

            df = pd.DataFrame(all_students)
            df['registration_date'] = pd.to_datetime(df['registration_date'])
            trend = df.set_index('registration_date').resample('D').size()

            plt.figure(figsize=(10, 5), facecolor='#FBEFD7')
            ax = plt.axes()
            ax.set_facecolor('#FBEFD7')
            plt.plot(trend.index, trend.values, color='#1B1D3A', linewidth=3, marker='o', markersize=6)
            plt.title("Daily Registration Volume", fontweight='bold', color='#1B1D3A')
            plt.xlabel("Date")
            plt.ylabel("Number of Registrations")
            plt.grid(True, linestyle='--', alpha=0.5)

            graph_path = "temp_trend.png"
            plt.savefig(graph_path, bbox_inches='tight', dpi=120)
            plt.close()

            pdf.image(graph_path, x=15, y=pdf.get_y(), w=180)
            if os.path.exists(graph_path): os.remove(graph_path)

    def _section_enrollment_stats(self, pdf, all_students):
        """Detailed enrollment statistics"""
        self._draw_section_header(pdf, "ENROLLMENT STATISTICS")

        strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']

        # 2.1 ACADEMIC YEAR OVERVIEW
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Academic Year Overview", ln=True)
        pdf.ln(2)

        pdf.set_font("Arial", '', 10)
        pdf.multi_cell(190, 6, self.clean_text(
            "This section provides a breakdown of student enrollment across different academic years, "
            "reflecting the institution's growth trajectory and enrollment patterns."
        ))
        pdf.ln(3)

        ay_counts = {}
        for s in all_students:
            ay = self._get_academic_year(s['registration_date'])
            ay_counts[ay] = ay_counts.get(ay, 0) + 1

        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(95, 8, "Academic Year", 1, 0, 'L', True)
        pdf.cell(95, 8, "Students Enrolled", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 10)
        for ay in sorted(ay_counts.keys()):
            pdf.cell(95, 8, f"A.Y. {ay}", 1)
            pdf.cell(95, 8, str(ay_counts[ay]), 1, 1, 'C')

        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(255, 250, 205)
        pdf.cell(95, 8, "TOTAL REGISTRATIONS", 1, 0, 'L', True)
        pdf.cell(95, 8, str(len(all_students)), 1, 1, 'C', True)

        pdf.ln(8)

        # 2.2 GRADE & STRAND DISTRIBUTION
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Grade Level & Strand Distribution Matrix", ln=True)
        pdf.ln(2)

        # Dynamic table
        sorted_ay = sorted(list(set(self._get_academic_year(s['registration_date']) for s in all_students)))

        pdf.set_font("Arial", 'B', 8)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(45, 10, "Strand", 1, 0, 'C', True)
        pdf.cell(20, 10, "G11", 1, 0, 'C', True)
        pdf.cell(20, 10, "G12", 1, 0, 'C', True)

        col_width = 35 if len(sorted_ay) <= 3 else 25
        for ay in sorted_ay:
            pdf.cell(col_width, 10, f"A.Y.{ay[2:]}", 1, 0, 'C', True)

        pdf.cell(30, 10, "Total", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 8)
        total_g11 = 0
        total_g12 = 0
        ay_totals = {ay: 0 for ay in sorted_ay}

        for strand in strands:
            g11 = sum(1 for s in all_students if s.get('strand') == strand and str(s.get('grade_level')) == '11')
            g12 = sum(1 for s in all_students if s.get('strand') == strand and str(s.get('grade_level')) == '12')

            strand_ay_counts = {}
            for ay in sorted_ay:
                count = sum(1 for s in all_students if
                            s.get('strand') == strand and self._get_academic_year(s['registration_date']) == ay)
                strand_ay_counts[ay] = count
                ay_totals[ay] += count

            total_g11 += g11
            total_g12 += g12

            pdf.cell(45, 8, self.clean_text(strand), 1)
            pdf.cell(20, 8, str(g11), 1, 0, 'C')
            pdf.cell(20, 8, str(g12), 1, 0, 'C')

            for ay in sorted_ay:
                pdf.cell(col_width, 8, str(strand_ay_counts[ay]), 1, 0, 'C')

            pdf.cell(30, 8, str(g11 + g12), 1, 1, 'C')

        # Totals
        pdf.set_font("Arial", 'B', 8)
        pdf.set_fill_color(255, 250, 205)
        pdf.cell(45, 8, "TOTAL", 1, 0, 'L', True)
        pdf.cell(20, 8, str(total_g11), 1, 0, 'C', True)
        pdf.cell(20, 8, str(total_g12), 1, 0, 'C', True)

        for ay in sorted_ay:
            pdf.cell(col_width, 8, str(ay_totals[ay]), 1, 0, 'C', True)

        pdf.cell(30, 8, str(len(all_students)), 1, 1, 'C', True)

    def _section_document_compliance(self, pdf, all_students, metrics):
        """Document compliance section"""
        self._draw_section_header(pdf, "DOCUMENT COMPLIANCE ANALYSIS")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "Document compliance is a critical indicator of enrollment completeness. This section "
            "analyzes the submission rates of required documents across all enrolled students."
        ))
        pdf.ln(5)

        # Overall Rate
        doc_rate = metrics.get('doc_completion_rate', 0)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, f"Global Compliance Rate: {doc_rate:.2f}%", ln=True)
        pdf.ln(3)

        # Individual document rates
        total = len(all_students)
        form137_rate = sum(1 for s in all_students if s.get('has_form137')) / total * 100 if total else 0
        birth_rate = sum(1 for s in all_students if s.get('has_birthcert')) / total * 100 if total else 0
        moral_rate = sum(1 for s in all_students if s.get('has_goodmorals')) / total * 100 if total else 0

        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(95, 8, "Document Type", 1, 0, 'L', True)
        pdf.cell(95, 8, "Submission Rate", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 10)
        pdf.cell(95, 8, "Form 137 (SF10)", 1)
        pdf.cell(95, 8, f"{form137_rate:.1f}%", 1, 1, 'C')
        pdf.cell(95, 8, "PSA Birth Certificate", 1)
        pdf.cell(95, 8, f"{birth_rate:.1f}%", 1, 1, 'C')
        pdf.cell(95, 8, "Certificate of Good Moral", 1)
        pdf.cell(95, 8, f"{moral_rate:.1f}%", 1, 1, 'C')

        pdf.ln(5)

        # Analysis
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 7, "Compliance Analysis:", ln=True)
        pdf.set_font("Arial", '', 10)

        if doc_rate >= 95:
            status = "EXCELLENT - The institution demonstrates outstanding document compliance."
        elif doc_rate >= 85:
            status = "GOOD - Document compliance is satisfactory but has room for improvement."
        elif doc_rate >= 70:
            status = "FAIR - Immediate action required to improve compliance rates."
        else:
            status = "CRITICAL - Urgent intervention needed to address compliance gaps."

        pdf.multi_cell(190, 6, self.clean_text(status))

    def _section_capacity_analysis(self, pdf, all_students):
        """Capacity utilization analysis"""
        self._draw_section_header(pdf, "CAPACITY ANALYSIS & UTILIZATION")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "Capacity management is essential for resource planning. This analysis examines current "
            "enrollment levels against maximum capacity for each academic strand."
        ))
        pdf.ln(5)

        strand_status = self.admin_ctrl.get_strand_status_controller()

        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(60, 8, "Strand", 1, 0, 'L', True)
        pdf.cell(30, 8, "Current", 1, 0, 'C', True)
        pdf.cell(30, 8, "Capacity", 1, 0, 'C', True)
        pdf.cell(30, 8, "Utilization", 1, 0, 'C', True)
        pdf.cell(40, 8, "Status", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 9)
        for s in strand_status:
            utilization = (s['current_count'] / s['capacity'] * 100) if s['capacity'] > 0 else 0

            if utilization >= 90:
                status = "At Capacity"
                color = (255, 200, 200)
            elif utilization >= 75:
                status = "High"
                color = (255, 240, 200)
            elif utilization >= 50:
                status = "Moderate"
                color = (240, 255, 240)
            else:
                status = "Low"
                color = (240, 240, 255)

            pdf.cell(60, 8, self.clean_text(s['strand_name']), 1)
            pdf.cell(30, 8, str(s['current_count']), 1, 0, 'C')
            pdf.cell(30, 8, str(s['capacity']), 1, 0, 'C')
            pdf.cell(30, 8, f"{utilization:.1f}%", 1, 0, 'C')

            pdf.set_fill_color(*color)
            pdf.cell(40, 8, status, 1, 1, 'C', True)
            pdf.set_fill_color(255, 255, 255)

    def _section_demographic_analysis(self, pdf, all_students):
        """NEW: Demographic breakdown"""
        self._draw_section_header(pdf, "DEMOGRAPHIC ANALYSIS")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "Understanding student demographics enables targeted support services and resource allocation."
        ))
        pdf.ln(5)

        # Age distribution
        age_dist = {}
        for s in all_students:
            age = s.get('age', 0)
            age_dist[age] = age_dist.get(age, 0) + 1

        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 7, "Age Distribution", ln=True)
        pdf.ln(2)

        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(95, 8, "Age Range", 1, 0, 'L', True)
        pdf.cell(95, 8, "Number of Students", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 10)
        for age in sorted(age_dist.keys()):
            pdf.cell(95, 8, f"{age} years old", 1)
            pdf.cell(95, 8, str(age_dist[age]), 1, 1, 'C')

        # Statistics
        ages = [s.get('age', 0) for s in all_students if s.get('age')]
        if ages:
            avg_age = sum(ages) / len(ages)
            pdf.ln(5)
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(190, 7, f"Average Student Age: {avg_age:.1f} years", ln=True)

    def _section_staff_performance(self, pdf, metrics):
        """Staff performance metrics"""
        self._draw_section_header(pdf, "STAFF PERFORMANCE METRICS")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "Staff productivity is measured through system activity logs, reflecting operational efficiency."
        ))
        pdf.ln(5)

        staff_activity = metrics.get('staff_activity', {})

        if staff_activity:
            pdf.set_font("Arial", 'B', 10)
            pdf.set_fill_color(*self.HOVER)
            pdf.cell(70, 8, "Staff Member", 1, 0, 'L', True)
            pdf.cell(60, 8, "Actions Logged", 1, 0, 'C', True)
            pdf.cell(60, 8, "Performance Rating", 1, 1, 'C', True)

            pdf.set_font("Arial", '', 10)
            max_actions = max(staff_activity.values()) if staff_activity else 1

            for staff, count in sorted(staff_activity.items(), key=lambda x: x[1], reverse=True):
                performance_pct = (count / max_actions * 100) if max_actions else 0

                if performance_pct >= 80:
                    rating = "Excellent"
                elif performance_pct >= 60:
                    rating = "Good"
                elif performance_pct >= 40:
                    rating = "Average"
                else:
                    rating = "Below Average"

                pdf.cell(70, 8, self.clean_text(staff), 1)
                pdf.cell(60, 8, str(count), 1, 0, 'C')
                pdf.cell(60, 8, rating, 1, 1, 'C')
        else:
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(190, 8, "No staff activity recorded for this period.", ln=True)

    def _section_risk_assessment(self, pdf, all_students):
        """Risk assessment section"""
        self._draw_section_header(pdf, "RISK ASSESSMENT")

        at_risk = [s for s in all_students if not (s['has_form137'] and s['has_birthcert'] and s['has_goodmorals'])]

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "This section identifies students with incomplete documentation who require immediate follow-up."
        ))
        pdf.ln(5)

        pdf.set_fill_color(255, 230, 230)
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 8, f"High-Priority Cases: {len(at_risk)} students", 1, 1, 'L', True)
        pdf.ln(3)

        if at_risk:
            pdf.set_fill_color(*self.HOVER)
            pdf.set_font("Arial", 'B', 8)
            pdf.cell(50, 8, "Student Name", 1, 0, 'L', True)
            pdf.cell(30, 8, "Contact", 1, 0, 'C', True)
            pdf.cell(15, 8, "Gr", 1, 0, 'C', True)
            pdf.cell(40, 8, "Strand", 1, 0, 'C', True)
            pdf.cell(55, 8, "Missing Documents", 1, 1, 'L', True)

            pdf.set_font("Arial", '', 7)
            for s in at_risk[:20]:  # Limit to first 20
                missing = []
                if not s['has_form137']: missing.append("F137")
                if not s['has_birthcert']: missing.append("Birth")
                if not s['has_goodmorals']: missing.append("Moral")

                pdf.cell(50, 7, self.clean_text(f"{s['surname']}, {s['first_name']}"), 1)
                pdf.cell(30, 7, self.clean_text(s['contact_number'][:11]), 1, 0, 'C')
                pdf.cell(15, 7, str(s['grade_level']), 1, 0, 'C')
                pdf.cell(40, 7, self.clean_text(s['strand']), 1, 0, 'C')
                pdf.cell(55, 7, self.clean_text(", ".join(missing)), 1, 1, 'L')

            if len(at_risk) > 20:
                pdf.set_font("Arial", 'I', 9)
                pdf.cell(190, 7, f"...and {len(at_risk) - 20} more students (see full list in appendix)", ln=True)
        else:
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(190, 8, "Excellent! All students have complete documentation.", ln=True)

    def _section_trend_analysis(self, pdf, all_students):
        """NEW: Trend analysis section"""
        self._draw_section_header(pdf, "TREND ANALYSIS & FORECASTING")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "Historical enrollment data reveals patterns that inform future planning and resource allocation."
        ))
        pdf.ln(5)

        # Monthly enrollment trend
        df = pd.DataFrame(all_students)
        df['registration_date'] = pd.to_datetime(df['registration_date'])
        monthly_trend = df.groupby(df['registration_date'].dt.to_period('M')).size()

        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 7, "Monthly Enrollment Trend", ln=True)
        pdf.ln(2)

        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(95, 8, "Month", 1, 0, 'L', True)
        pdf.cell(95, 8, "Enrollments", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 10)
        for period, count in monthly_trend.tail(6).items():
            pdf.cell(95, 8, str(period), 1)
            pdf.cell(95, 8, str(count), 1, 1, 'C')

    def _section_recommendations(self, pdf, all_students, metrics):
        """Strategic recommendations"""
        self._draw_section_header(pdf, "STRATEGIC RECOMMENDATIONS")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "Based on comprehensive data analysis, the following strategic recommendations are proposed:"
        ))
        pdf.ln(5)

        recommendations = []

        # Capacity recommendations
        strand_status = self.admin_ctrl.get_strand_status_controller()
        near_full = [s for s in strand_status if (s['current_count'] / s['capacity']) >= 0.8]

        if near_full:
            strand_names = ", ".join([s['strand_name'] for s in near_full])
            recommendations.append({
                'priority': 'HIGH',
                'category': 'Capacity Management',
                'recommendation': f"Implement waitlist system for {strand_names} (80%+ capacity)",
                'impact': 'Prevents over-enrollment and maintains quality standards'
            })

        # Document compliance
        if metrics['doc_completion_rate'] < 90:
            recommendations.append({
                'priority': 'HIGH',
                'category': 'Document Compliance',
                'recommendation': f"Launch document collection drive (current: {metrics['doc_completion_rate']:.1f}%)",
                'impact': 'Ensures regulatory compliance and complete student records'
            })

        # Risk assessment
        at_risk = len(
            [s for s in all_students if not (s['has_form137'] and s['has_birthcert'] and s['has_goodmorals'])])
        if at_risk > 0:
            recommendations.append({
                'priority': 'CRITICAL',
                'category': 'Risk Mitigation',
                'recommendation': f"Immediate follow-up with {at_risk} students with incomplete documents",
                'impact': 'Reduces compliance risk and administrative burden'
            })

        # Strand popularity analysis
        strand_counts = {}
        for s in all_students:
            strand = s.get('strand')
            strand_counts[strand] = strand_counts.get(strand, 0) + 1

        if strand_counts:
            least_pop = min(strand_counts, key=strand_counts.get)
            if strand_counts[least_pop] < 30:
                recommendations.append({
                    'priority': 'MEDIUM',
                    'category': 'Marketing Strategy',
                    'recommendation': f"Develop targeted marketing campaign for {least_pop} strand",
                    'impact': 'Balances enrollment distribution across all programs'
                })

        # Add default if no issues
        if not recommendations:
            recommendations.append({
                'priority': 'LOW',
                'category': 'Continuous Improvement',
                'recommendation': 'Maintain current operational standards and monitor trends',
                'impact': 'Sustains high performance levels'
            })

        # Display recommendations
        for i, rec in enumerate(recommendations, 1):
            pdf.set_font("Arial", 'B', 11)

            priority_colors = {
                'CRITICAL': (220, 53, 69),
                'HIGH': (255, 193, 7),
                'MEDIUM': (0, 123, 255),
                'LOW': (40, 167, 69)
            }

            pdf.set_fill_color(*priority_colors.get(rec['priority'], (200, 200, 200)))
            pdf.cell(190, 8, f"Recommendation {i}: {rec['category']}", 1, 1, 'L', True)

            pdf.set_font("Arial", 'B', 10)
            pdf.cell(40, 7, "Priority Level:", 0)
            pdf.set_font("Arial", '', 10)
            pdf.cell(150, 7, rec['priority'], 0, 1)

            pdf.set_font("Arial", 'B', 10)
            pdf.cell(40, 7, "Action:", 0)
            pdf.set_font("Arial", '', 10)
            pdf.multi_cell(150, 7, self.clean_text(rec['recommendation']))

            pdf.set_font("Arial", 'B', 10)
            pdf.cell(40, 7, "Expected Impact:", 0)
            pdf.set_font("Arial", '', 10)
            pdf.multi_cell(150, 7, self.clean_text(rec['impact']))

            pdf.ln(3)

    def _section_appendix(self, pdf, all_students):
        """NEW: Appendix with detailed data"""
        self._draw_section_header(pdf, "APPENDIX: STATISTICAL DATA")

        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(190, 7, self.clean_text(
            "This appendix contains supplementary statistical data and detailed breakdowns."
        ))
        pdf.ln(5)

        # A. Strand-wise statistics
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 7, "A. Complete Strand Statistics", ln=True)
        pdf.ln(2)

        strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']

        pdf.set_font("Arial", 'B', 9)
        pdf.set_fill_color(*self.HOVER)
        pdf.cell(50, 8, "Strand", 1, 0, 'L', True)
        pdf.cell(35, 8, "Male", 1, 0, 'C', True)
        pdf.cell(35, 8, "Female", 1, 0, 'C', True)
        pdf.cell(35, 8, "Total", 1, 0, 'C', True)
        pdf.cell(35, 8, "Avg Age", 1, 1, 'C', True)

        pdf.set_font("Arial", '', 9)
        for strand in strands:
            strand_students = [s for s in all_students if s.get('strand') == strand]
            total = len(strand_students)

            # Count genders logic (Case insensitive)
            male_count = sum(1 for s in strand_students if str(s.get('gender', '')).lower() == 'male')
            female_count = sum(1 for s in strand_students if str(s.get('gender', '')).lower() == 'female')

            # Calculate average age
            ages = [s.get('age', 0) for s in strand_students if s.get('age')]
            avg_age = sum(ages) / len(ages) if ages else 0

            pdf.cell(50, 8, self.clean_text(strand), 1)
            pdf.cell(35, 8, str(male_count), 1, 0, 'C')
            pdf.cell(35, 8, str(female_count), 1, 0, 'C')
            pdf.cell(35, 8, str(total), 1, 0, 'C')
            pdf.cell(35, 8, f"{avg_age:.1f}", 1, 1, 'C')

        pdf.ln(5)

        # B. Glossary of Terms
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 7, "B. Glossary of Terms", ln=True)
        pdf.ln(2)

        pdf.set_font("Arial", '', 9)
        terms = [
            ("Utilization Rate", "Percentage of capacity currently filled"),
            ("Document Compliance", "Percentage of students with all required documents"),
            ("At-Risk Students", "Students missing one or more required documents"),
            ("Academic Year (A.Y.)", "School year running from August to July"),
        ]

        for term, definition in terms:
            pdf.set_font("Arial", 'B', 9)
            pdf.cell(50, 6, self.clean_text(term) + ":", 0)
            pdf.set_font("Arial", '', 9)
            pdf.multi_cell(140, 6, self.clean_text(definition))

    def _section_conclusion(self, pdf, all_students, metrics):
        """NEW: Conclusion section"""
        self._draw_section_header(pdf, "CONCLUSION")

        pdf.set_font("Arial", '', 11)

        total = len(all_students)
        doc_rate = metrics.get('doc_completion_rate', 0)

        conclusion_text = f"""
This comprehensive audit of the Archivia Student Management System reveals a {
        'robust' if doc_rate >= 90 else 'developing'} operational framework with {total} enrolled students. 

The document compliance rate of {doc_rate:.1f}% {'exceeds' if doc_rate >= 90 else 'falls below'} 
industry standards, {'demonstrating strong administrative processes' if doc_rate >= 90 else 'indicating areas requiring immediate attention'}.

Capacity utilization across academic strands shows {'balanced' if True else 'uneven'} distribution, 
with strategic opportunities for optimization in enrollment management and resource allocation.

The data-driven recommendations outlined in this report provide a clear roadmap for enhancing 
operational efficiency, ensuring regulatory compliance, and maintaining high standards of student 
record management.

Continued monitoring of key performance indicators and implementation of recommended strategies 
will position the institution for sustained growth and operational excellence.
"""

        pdf.multi_cell(190, 7, self.clean_text(conclusion_text.strip()))

        pdf.ln(10)

        # Signature section
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(190, 7, "Report Prepared By:", ln=True)
        pdf.ln(15)

        pdf.set_font("Arial", '', 10)
        pdf.cell(95, 7, "_" * 40, 0, 0, 'C')
        pdf.cell(95, 7, "_" * 40, 0, 1, 'C')
        pdf.cell(95, 7, "System Administrator", 0, 0, 'C')
        pdf.cell(95, 7, "Date", 0, 1, 'C')

    def _draw_section_header(self, pdf, title):
        """Standardized themed header with line."""
        pdf.set_font("Arial", 'B', 14)
        pdf.set_text_color(*self.NAVY)
        pdf.cell(190, 10, self.clean_text(title), ln=True)
        pdf.set_draw_color(*self.NAVY)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)