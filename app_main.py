# app_main.py - FULL INTEGRATED VERSION (UNCUT & RESTYLED)
import os
import sys
from datetime import datetime

# --- 1. ENVIRONMENT & COMPATIBILITY FIXES ---
os.environ["QT_API"] = "pyqt6"

# --- 2. CRITICAL PATH MODIFICATION ---
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(ROOT_DIR)
sys.path.append(os.path.join(ROOT_DIR, 'Controller'))
sys.path.append(os.path.join(ROOT_DIR, 'View'))
sys.path.append(os.path.join(ROOT_DIR, 'Model'))

# --- 3. GRAPHING IMPORTS ---
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# --- 4. PYQT6 IMPORTS ---
from PyQt6.QtWidgets import (
    QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QFrame, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView
)
from PyQt6.QtCore import Qt, QTimer, QTime, QDate, QRectF, QPoint
from PyQt6.QtGui import QPixmap, QIcon, QPainter, QColor, QPen, QBrush, QPolygon

# --- 5. SYSTEM IMPORTS ---
from student_controller import StudentController
from user_controller import UserController
from admin_controller import AdminController
from utils import QSS_STYLESHEET, center_window

# --- View Imports ---
from registration_window import RegistrationWindow
from view_records_window import ViewRecordsWindow
from manage_users_window import ManageUsersWindow
from reports_window import ReportsWindow
from activity_logs_window import ActivityLogsWindow
from strand_control_window import StrandControlWindow


# --- 6. AGE DISTRIBUTION GRAPH COMPONENT ---
class AgeDistributionChart(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        plt.rcParams['axes.facecolor'] = '#FBEFD7'
        plt.rcParams['figure.facecolor'] = '#FBEFD7'

        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)

    def update_chart(self, age_data):
        self.axes.clear()
        if not age_data:
            self.axes.text(0.5, 0.5, "No Data Available", ha='center', va='center', color='#1B1D3A')
            self.draw()
            return

        ages = sorted(age_data.keys())
        counts = [age_data[age] for age in ages]
        self.axes.bar(ages, counts, color='#1B1D3A')  # Archivia Navy

        self.axes.set_title("Student Age Distribution", color='#1B1D3A', fontweight='bold', fontsize=10)
        self.axes.set_xlabel("Age", color='#444466', fontsize=8)
        self.axes.set_ylabel("Count", color='#444466', fontsize=8)

        self.axes.spines['top'].set_visible(False)
        self.axes.spines['right'].set_visible(False)
        self.axes.tick_params(colors='#1B1D3A', labelsize=8)
        self.fig.tight_layout()
        self.draw()


# --- 7. CUSTOM CLOCK WIDGET ---
class DashboardClock(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        self.setFixedHeight(180)

        layout = QVBoxLayout(self)

        self.time_label = QLabel()
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setStyleSheet("font-size: 48px; font-weight: bold; color: #1B1D3A; border: none;")

        self.date_label = QLabel()
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_label.setStyleSheet("font-size: 18px; font-weight: 500; color: #444466; border: none;")

        layout.addStretch()
        layout.addWidget(self.time_label)
        layout.addWidget(self.date_label)
        layout.addStretch()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)

        self.update_time()

    def update_time(self):
        current_time = QTime.currentTime().toString("hh:mm AP")
        current_date = QDate.currentDate().toString("dddd, MMMM d, yyyy")
        self.time_label.setText(current_time)
        self.date_label.setText(current_date)


# --- 8. SECURE LOGIN WINDOW ---
class ArchiviaLoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Archivia Login")
        self.user_controller = UserController()
        self.setStyleSheet(QSS_STYLESHEET)
        center_window(self, 1200, 750)

        # Track login attempts for security
        self.login_attempts = {'Admin': 0, 'Staff': 0}
        self.max_attempts = 3

        # Track which portal is active
        self.active_portal = None

        self.setup_ui()

    def create_eye_icon(self, is_visible):
        """Creates eye icon for password visibility toggle"""
        size = 24
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor("#444466")
        pen = QPen(color)
        pen.setWidth(3)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawEllipse(2, 6, 20, 12)
        if is_visible:
            painter.setBrush(QBrush(color))
            painter.drawEllipse(9, 9, 6, 6)
        else:
            painter.drawLine(4, 4, 20, 20)
        painter.end()
        return QIcon(pixmap)

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(40)

        # LEFT SIDE: BRANDING & PORTAL SELECTION
        left_frame = QFrame()
        left_frame.setObjectName("contentWidget")
        left_layout = QVBoxLayout(left_frame)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.setSpacing(25)

        # Logo
        logo_label = QLabel()
        if os.path.exists("ARCHIVIA.png"):
            pix = QPixmap("ARCHIVIA.png")
            if not pix.isNull():
                logo_label.setPixmap(pix.scaledToWidth(320, Qt.TransformationMode.SmoothTransformation))
        else:
            logo_label.setText("ARCHIVIA")
            logo_label.setStyleSheet("font-size: 48px; font-weight: bold; color: #1B1D3A;")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(logo_label)

        system_title = QLabel("SHS REGISTRATION SYSTEM")
        system_title.setStyleSheet("font-size: 18px; font-weight: 600; color: #444466; font-family: 'Georgia', serif;")
        system_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(system_title)

        left_layout.addSpacing(30)

        portal_title = QLabel("SELECT YOUR PORTAL")
        portal_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #1B1D3A; letter-spacing: 2px;")
        portal_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(portal_title)

        # --- ADMIN PORTAL BUTTON ---
        self.admin_portal_btn = QPushButton()
        self.admin_portal_btn.setObjectName("portalButton")
        self.admin_portal_btn.setFixedSize(280, 100)
        self.admin_portal_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        admin_bg_id = QFrame(self.admin_portal_btn)
        admin_bg_id.setObjectName("bgIdentifier")
        admin_bg_id.setGeometry(0, 0, 280, 100)
        admin_bg_id.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        admin_bg_id.lower()

        admin_btn_layout = QVBoxLayout(self.admin_portal_btn)
        admin_btn_layout.setContentsMargins(1, 1, 1, 1)
        admin_btn_layout.setSpacing(5)

        # Removed explicit color hexes here; controlled by CSS below
        admin_text = QLabel("ADMIN LOGIN")
        admin_text.setStyleSheet("font-size: 18px; font-weight: bold; border: none; background: transparent;")
        admin_text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        admin_desc = QLabel("System Administrator")
        admin_desc.setStyleSheet("font-size: 12px; font-style: italic; border: none; background: transparent;")
        admin_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)

        admin_btn_layout.addStretch()
        admin_btn_layout.addWidget(admin_text)
        admin_btn_layout.addWidget(admin_desc)
        admin_btn_layout.addStretch()

        self.admin_portal_btn.clicked.connect(lambda: self.select_portal('Admin'))
        left_layout.addWidget(self.admin_portal_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # --- STAFF PORTAL BUTTON ---
        self.staff_portal_btn = QPushButton()
        self.staff_portal_btn.setObjectName("portalButton")
        self.staff_portal_btn.setFixedSize(280, 100)
        self.staff_portal_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        # RECTANGLE BACKGROUND IDENTIFIER
        staff_bg_id = QFrame(self.staff_portal_btn)
        staff_bg_id.setObjectName("bgIdentifier")
        staff_bg_id.setGeometry(0, 0, 280, 100)
        staff_bg_id.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        staff_bg_id.lower()

        staff_btn_layout = QVBoxLayout(self.staff_portal_btn)
        staff_btn_layout.setContentsMargins(1, 1, 1, 1)
        staff_btn_layout.setSpacing(5)

        # Removed explicit color hexes here; controlled by CSS below
        staff_text = QLabel("STAFF LOGIN")
        staff_text.setStyleSheet("font-size: 18px; font-weight: bold; border: none; background: transparent;")
        staff_text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        staff_desc = QLabel("Registrar Staff")
        staff_desc.setStyleSheet("font-size: 12px; font-style: italic; border: none; background: transparent;")
        staff_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)

        staff_btn_layout.addStretch()
        staff_btn_layout.addWidget(staff_text)
        staff_btn_layout.addWidget(staff_desc)
        staff_btn_layout.addStretch()

        self.staff_portal_btn.clicked.connect(lambda: self.select_portal('Staff'))
        left_layout.addWidget(self.staff_portal_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        left_layout.addStretch()
        security_notice = QLabel("ARCHIVIA LOG IN")
        security_notice.setStyleSheet("font-size: 10px; color: #2E7D32; font-weight: bold;")
        security_notice.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(security_notice)

        # RIGHT SIDE: LOGIN FORM
        self.login_frame = QFrame()
        self.login_frame.setObjectName("loginFrame")
        self.login_frame.setFixedSize(450, 650)
        self.login_frame.setVisible(False)
        login_layout = QVBoxLayout(self.login_frame)
        login_layout.setContentsMargins(40, 30, 40, 30)
        login_layout.setSpacing(15)

        self.form_title = QLabel("Please Select a Portal")
        self.form_title.setObjectName("h1Title")
        self.form_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        login_layout.addWidget(self.form_title)

        self.portal_badge = QLabel()
        self.portal_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.portal_badge.setVisible(False)
        login_layout.addWidget(self.portal_badge)

        login_layout.addSpacing(20)
        login_layout.addWidget(QLabel("Username", styleSheet="font-weight: bold; color: #444466;"))
        self.username_entry = QLineEdit()
        self.username_entry.setPlaceholderText("Enter your username")
        self.username_entry.setMinimumHeight(50)
        login_layout.addWidget(self.username_entry)

        login_layout.addWidget(QLabel("Password", styleSheet="font-weight: bold; color: #444466;"))
        pass_container = QWidget()
        pass_layout = QHBoxLayout(pass_container)
        pass_layout.setContentsMargins(0, 0, 0, 0)
        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_entry.setPlaceholderText("Enter your password")
        self.password_entry.setMinimumHeight(50)
        self.toggle_btn = QPushButton()
        self.toggle_btn.setFixedSize(50, 50)
        self.toggle_btn.setIcon(self.create_eye_icon(False))
        self.toggle_btn.setIconSize(self.toggle_btn.size() * 0.6)
        self.toggle_btn.setStyleSheet("""
            QPushButton { background-color: transparent; border: 2px solid #444466; border-radius: 8px; }
            QPushButton:hover { background-color: #E6E0C8; border: 2px solid #1B1D3A; }
        """)
        self.toggle_btn.clicked.connect(self.toggle_password_visibility)
        pass_layout.addWidget(self.password_entry)
        pass_layout.addWidget(self.toggle_btn)
        login_layout.addWidget(pass_container)

        login_layout.addSpacing(30)
        self.login_btn = QPushButton("AUTHENTICATE")
        self.login_btn.setObjectName("accentButton")
        self.login_btn.setMinimumHeight(50)
        self.login_btn.clicked.connect(self.login)
        login_layout.addWidget(self.login_btn)

        self.back_btn = QPushButton("← BACK TO PORTAL SELECTION")
        self.back_btn.setObjectName("secondaryButton")
        self.back_btn.setMinimumHeight(45)
        self.back_btn.clicked.connect(self.go_back)
        login_layout.addWidget(self.back_btn)

        login_layout.addStretch()
        self.attempt_label = QLabel()
        self.attempt_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.attempt_label.setStyleSheet("font-size: 11px; color: #D32F2F; font-weight: bold;")
        self.attempt_label.setVisible(False)
        login_layout.addWidget(self.attempt_label)

        main_layout.addWidget(left_frame)
        main_layout.addWidget(self.login_frame)

        # UPDATED STYLESHEET FOR NAVY BUTTONS WITH CREAM TEXT AND RECTANGLE IDENTIFIER
        self.setStyleSheet(self.styleSheet() + """
            QPushButton#portalButton { 
                background-color: #1B1D3A; /* Navy Background */
                border: 2px solid #FBEFD7; /* Cream Border */
                border-radius: 15px; 
            }
            QPushButton#portalButton:hover { 
                background-color: #FBEFD7; /* Invert to Cream on Hover */
                border: 2px solid #1B1D3A; /* Navy Border on Hover */
                color: #1B1D3A;
            }
            /* Ensure labels inside change color on hover */
            QPushButton#portalButton QLabel {
                color: #FBEFD7; /* Cream text default */
            }
            QPushButton#portalButton:hover QLabel {
                color: #1B1D3A; /* Navy text on hover */
            }
            /* Style for the background rectangle identifier */
            QFrame#bgIdentifier {
                background-color: rgba(251, 239, 215, 40); /* Faint Cream Rectangle */
                border-radius: 15px;
            }
            /* Hide the identifier on hover so it doesn't clash with the cream background */
            QPushButton#portalButton:hover QFrame#bgIdentifier {
                background-color: transparent;
            }
        """)

    def select_portal(self, portal_type):
        self.active_portal = portal_type
        self.login_attempts[portal_type] = 0
        self.attempt_label.setVisible(False)
        self.username_entry.clear()
        self.password_entry.clear()
        if portal_type == 'Admin':
            self.form_title.setText("Administrator Portal")
            self.portal_badge.setText("ADMIN ACCESS")
            self.portal_badge.setStyleSheet("background-color: #1B1D3A; color: #FBEFD7; border-radius: 15px; padding: 8px 20px; font-size: 12px; font-weight: bold;")
        else:
            self.form_title.setText("Staff Portal")
            self.portal_badge.setText("STAFF ACCESS")
            self.portal_badge.setStyleSheet("background-color: #1B1D3A; color: #FBEFD7; border-radius: 15px; padding: 8px 20px; font-size: 12px; font-weight: bold;")
        self.portal_badge.setVisible(True)
        self.login_frame.setVisible(True)
        self.username_entry.setFocus()

    def go_back(self):
        self.active_portal = None
        self.login_frame.setVisible(False)
        self.attempt_label.setVisible(False)

    def toggle_password_visibility(self):
        if self.password_entry.echoMode() == QLineEdit.EchoMode.Password:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_btn.setIcon(self.create_eye_icon(True))
        else:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_btn.setIcon(self.create_eye_icon(False))

    def login(self):
        if not self.active_portal: return
        username = self.username_entry.text().strip()
        password = self.password_entry.text()
        if self.login_attempts[self.active_portal] >= self.max_attempts:
            QMessageBox.critical(self, "Access Locked", "Too many failed login attempts.")
            self.go_back()
            return
        success, message, user_data = self.user_controller.authenticate_user(self.active_portal, username, password)
        if success:
            QMessageBox.information(self, "Login Successful", f"Welcome, {username}!")
            self.dashboard = ArchiviaDashboard(self.active_portal, self.user_controller)
            self.dashboard.set_controller_context(user_data)
            self.dashboard.show()
            self.close()
        else:
            self.login_attempts[self.active_portal] += 1
            remaining = self.max_attempts - self.login_attempts[self.active_portal]
            if remaining > 0:
                self.attempt_label.setText(f"⚠️ Invalid credentials. {remaining} attempt(s) remaining.")
                self.attempt_label.setVisible(True)
                self.password_entry.clear()
                self.password_entry.setFocus()
            else:
                QMessageBox.critical(self, "Portal Locked", "Maximum attempts exceeded.")
                self.go_back()


# --- 9. MAIN DASHBOARD ---
class ArchiviaDashboard(QMainWindow):
    def __init__(self, user_type, user_controller_instance):
        super().__init__()
        self.user_type, self.user_controller = user_type, user_controller_instance
        self.student_controller, self.admin_controller = StudentController(), AdminController()
        self.setWindowTitle(f"Archivia - {user_type} Dashboard")
        self.setStyleSheet(QSS_STYLESHEET)
        self.showMaximized()
        self.setup_ui()
        self.update_all_cards()

    def set_controller_context(self, user_data):
        self.student_controller.set_current_user_context(user_data)
        self.admin_controller.set_current_user_context(user_data)

    def create_strand_table(self):
        table = QTableWidget()
        table.setObjectName("strandGraphTable")
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Strand", "Capacity", "Enrollment Visual"])
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setShowGrid(False)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(60)
        h = table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(0, 180)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(1, 100)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        return table

    def create_grade_distribution_table(self):
        table = QTableWidget()
        table.setObjectName("strandGraphTable")
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Strand", "Grade 11", "Grade 12"])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        h = table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        return table

    def update_strand_table_data(self):
        all_students = self.student_controller.get_all_students()
        strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']
        CAPACITY = 500
        C11, C12, CBG = "#1B1D3A", "#4A4E85", "#EBE5D5"
        self.strand_table.setRowCount(len(strands))
        for row, strand in enumerate(strands):
            s_list = [s for s in all_students if s.get('strand') == strand]
            g11 = sum(1 for s in s_list if str(s.get('grade_level')) == '11')
            g12 = sum(1 for s in s_list if str(s.get('grade_level')) == '12')
            total = g11 + g12
            self.strand_table.setItem(row, 0, QTableWidgetItem(strand))
            count_item = QTableWidgetItem(f"{total} / {CAPACITY}")
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.strand_table.setItem(row, 1, count_item)
            container = QWidget()
            bar_lay = QHBoxLayout(container)
            bar_lay.setContentsMargins(10, 15, 10, 15)
            bar_lay.setSpacing(0)
            if g11 > 0:
                b11 = QFrame()
                rad = "6px 0px 0px 6px" if g12 > 0 or total < CAPACITY else "6px"
                b11.setStyleSheet(f"background-color: {C11}; border-radius: {rad};")
                bar_lay.addWidget(b11, stretch=g11)
            if g12 > 0:
                b12 = QFrame()
                rad = "0px 6px 6px 0px" if total == CAPACITY else "0px"
                if g11 == 0: rad = "6px 0px 0px 6px"
                b12.setStyleSheet(f"background-color: {C12}; border-radius: {rad};")
                bar_lay.addWidget(b12, stretch=g12)
            rem = CAPACITY - total
            if rem > 0:
                ghost = QFrame()
                rad = "6px" if total == 0 else "0px 6px 6px 0px"
                ghost.setStyleSheet(f"background-color: {CBG}; border-radius: {rad};")
                bar_lay.addWidget(ghost, stretch=rem)
            self.strand_table.setCellWidget(row, 2, container)

    def update_grade_distribution(self):
        all_students = self.student_controller.get_all_students()
        strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']
        self.grade_dist_table.setRowCount(len(strands))
        for row, strand in enumerate(strands):
            s_list = [s for s in all_students if s.get('strand') == strand]
            g11_count = sum(1 for s in s_list if str(s.get('grade_level')) == '11')
            g12_count = sum(1 for s in s_list if str(s.get('grade_level')) == '12')
            self.grade_dist_table.setItem(row, 0, QTableWidgetItem(strand))
            self.grade_dist_table.setItem(row, 1, QTableWidgetItem(str(g11_count)))
            self.grade_dist_table.setItem(row, 2, QTableWidgetItem(str(g12_count)))

    def update_daily_stats(self):
        all_students = self.student_controller.get_all_students()
        today = datetime.now().date()
        count_today = 0
        for s in all_students:
            reg_date = s.get('registration_date')
            if isinstance(reg_date, str):
                try:
                    reg_date = datetime.strptime(reg_date, "%Y-%m-%d %H:%M:%S").date()
                except: continue
            elif isinstance(reg_date, datetime):
                reg_date = reg_date.date()
            if reg_date == today: count_today += 1
        self.today_count_lbl.setText(str(count_today))

    def update_risk_card(self):
        if hasattr(self, 'risk_count_lbl'):
            risk_count = self.student_controller.get_incomplete_document_count()
            self.risk_count_lbl.setText(str(risk_count))

    def update_all_cards(self):
        self.update_strand_table_data()
        self.update_grade_distribution()
        self.update_daily_stats()
        if self.user_type == "Staff":
            self.update_risk_card()
        metrics = self.admin_controller.get_comprehensive_analytics()
        self.age_chart.update_chart(metrics.get("age_distribution", {}))

    def setup_ui(self):
        central = QWidget()
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame(objectName="sidebar")
        sidebar.setFixedWidth(280)
        side_lay = QVBoxLayout(sidebar)
        side_lay.setContentsMargins(0, 30, 0, 0)

        profile_box = QFrame(objectName="profileFrame")
        profile_box.setFixedHeight(180)
        p_lay = QVBoxLayout(profile_box)
        avatar = QLabel(self.user_type[0])
        avatar.setObjectName("avatarLabel")
        avatar.setFixedSize(60, 60)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        u_name = QLabel(self.user_controller.current_user.get('username', 'User'))
        u_name.setObjectName("userName")
        u_role = QLabel(f"• {self.user_type} Account")
        u_role.setObjectName("userRole")
        p_lay.addWidget(avatar, alignment=Qt.AlignmentFlag.AlignCenter)
        p_lay.addWidget(u_name, alignment=Qt.AlignmentFlag.AlignCenter)
        p_lay.addWidget(u_role, alignment=Qt.AlignmentFlag.AlignCenter)
        side_lay.addWidget(profile_box)

        nav_container = QVBoxLayout()
        def create_nav_btn(text, icon, func):
            btn = QPushButton(f"  {icon}   {text}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(func)
            return btn

        if self.user_type == "Admin":
            nav_container.addWidget(create_nav_btn("Reports", "📈", self.open_reports_window))
            nav_container.addWidget(create_nav_btn("Strand Control", "🔒", self.open_strand_control))
            nav_container.addWidget(create_nav_btn("Activity Logs", "📋", self.open_activity_logs))
            nav_container.addWidget(create_nav_btn("Manage Users", "👥", self.open_manage_users))
        else:
            nav_container.addWidget(create_nav_btn("Registration", "👤", self.open_registration))
            nav_container.addWidget(create_nav_btn("Student Records", "📂", self.open_view_records))

        side_lay.addLayout(nav_container)
        side_lay.addStretch()
        out_btn = QPushButton("  🚪   LOGOUT")
        out_btn.setObjectName("logoutButton")
        out_btn.clicked.connect(self.logout)
        side_lay.addWidget(out_btn)

        content = QWidget(objectName="contentWidget")
        cont_lay = QVBoxLayout(content)
        cont_lay.setContentsMargins(30, 40, 30, 30)

        header_layout = QHBoxLayout()
        logo_lbl = QLabel()
        if os.path.exists("ARCHIVIA.png"):
            logo_lbl.setPixmap(QPixmap("ARCHIVIA.png").scaledToHeight(150, Qt.TransformationMode.SmoothTransformation))
        header_layout.addWidget(logo_lbl)
        header_layout.addWidget(QLabel(f"Welcome, {self.user_type}!", objectName="welcomeLabel"))
        header_layout.addStretch()
        cont_lay.addLayout(header_layout)

        if self.user_type == "Staff":
            act_lay = QHBoxLayout()
            risk_card = QFrame(objectName="card")
            risk_card.setFixedHeight(180)
            r_lay = QVBoxLayout(risk_card)
            r_lay.addWidget(QLabel("⚠️", styleSheet="font-size: 40px; border:none;"), alignment=Qt.AlignmentFlag.AlignCenter)
            self.risk_count_lbl = QLabel("0", objectName="cardValue")
            r_lay.addWidget(self.risk_count_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
            r_lay.addWidget(QLabel("Students with Lacking Documents", objectName="cardDesc"), alignment=Qt.AlignmentFlag.AlignCenter)
            act_lay.addWidget(risk_card)
            act_lay.addWidget(DashboardClock())
            cont_lay.addLayout(act_lay)

        mon_row = QHBoxLayout()
        s_box = QFrame(objectName="card")
        s_lay = QVBoxLayout(s_box)
        s_lay.addWidget(QLabel("Strand Capacity Monitor", objectName="cardTitle"))
        self.strand_table = self.create_strand_table()
        s_lay.addWidget(self.strand_table)
        mon_row.addWidget(s_box, stretch=2)

        a_box = QFrame(objectName="card")
        a_lay = QVBoxLayout(a_box)
        a_lay.addWidget(QLabel("Age Distribution", objectName="cardTitle"))
        self.age_chart = AgeDistributionChart(self)
        a_lay.addWidget(self.age_chart)
        mon_row.addWidget(a_box, stretch=1)
        cont_lay.addLayout(mon_row)

        bottom_row = QHBoxLayout()
        dist_box = QFrame(objectName="card")
        dist_box_lay = QVBoxLayout(dist_box)
        dist_box_lay.addWidget(QLabel("Grade Level by Strand", objectName="cardTitle"))
        self.grade_dist_table = self.create_grade_distribution_table()
        dist_box_lay.addWidget(self.grade_dist_table)
        bottom_row.addWidget(dist_box, stretch=2)

        snap_box = QFrame(objectName="card")
        snap_lay = QVBoxLayout(snap_box)
        snap_lay.addWidget(QLabel("Daily Snapshot", objectName="cardTitle"), alignment=Qt.AlignmentFlag.AlignCenter)
        self.today_count_lbl = QLabel("0", objectName="cardValue")
        snap_lay.addWidget(self.today_count_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        snap_lay.addWidget(QLabel("Students Registered Today", objectName="cardDesc"), alignment=Qt.AlignmentFlag.AlignCenter)
        bottom_row.addWidget(snap_box, stretch=1)

        cont_lay.addLayout(bottom_row)
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)
        self.setCentralWidget(central)

    def logout(self):
        confirm = QMessageBox.question(self, "Logout", "Are you sure you want to exit?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            self.user_controller.logout_user()
            self.login_win = ArchiviaLoginWindow()
            self.login_win.show()
            self.close()

    def open_registration(self):
        RegistrationWindow(self, self.student_controller).exec(); self.update_all_cards()

    def open_view_records(self):
        ViewRecordsWindow(self, self.student_controller).exec(); self.update_all_cards()

    def open_reports_window(self):
        ReportsWindow(self, self.admin_controller, self.student_controller).exec()

    def open_manage_users(self):
        ManageUsersWindow(self, self.user_controller).exec()

    def open_strand_control(self):
        StrandControlWindow(self, self.admin_controller).exec()

    def open_activity_logs(self):
        ActivityLogsWindow(self, self.admin_controller).exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ArchiviaLoginWindow()
    win.show()
    sys.exit(app.exec())