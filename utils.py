# utils.py - FULL INTEGRATED VERSION (UNCUT)
import sys
import os
import subprocess
import tempfile
from PyQt6.QtWidgets import QMessageBox, QApplication
from PyQt6.QtCore import Qt

# --- ARCHIVIA THEME & STYLESHEET ---
# Palette Reference:
# Background (Cream):  #FBEFD7
# Foreground (Navy):   #1B1D3A
# Accent (Red):        #D32F2F
# Success (Green):     #2E7D32
# Warning (Amber):     #F57F17

QSS_STYLESHEET = """
/* --- 1. GLOBAL SETTINGS (Body Text) --- */
QWidget, QMainWindow {
    background-color: #FBEFD7; 
    color: #1B1D3A; 
    font-family: "Segoe UI", "Helvetica", sans-serif;
    font-size: 14px;
}

QWidget#contentWidget {
    background-color: #FBEFD7; 
}

/* --- 2. TYPOGRAPHY (The "Archivia" Serif Look) --- */
QLabel#h1Title, QLabel#cardTitle, QLabel#welcomeLabel {
    font-family: "Georgia", "Times New Roman", serif;
}

QLabel#h1Title {
    font-size: 26px;
    font-weight: 700;
    color: #1B1D3A;
    margin-bottom: 10px;
}

QLabel#welcomeLabel {
    font-size: 42px;      
    font-weight: 800;     
    color: #1B1D3A;       
    padding: 20px 20px 10px 20px; 
}

QLabel#cardTitle {
    font-size: 18px; 
    font-weight: 700;
    color: #1B1D3A;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 5px;
}

QLabel#cardValue {
    font-size: 36px;
    font-weight: 800;
    color: #1B1D3A;
    font-family: "Segoe UI", "Helvetica", sans-serif; 
}

QLabel#cardDesc {
    font-size: 13px;
    color: #444466;
    font-style: italic;
}

/* --- 3. SIDEBAR & NAVIGATION --- */
QFrame#sidebar {
    background-color: #FBEFD7; 
    border-right: 2px solid #1B1D3A; 
}

QFrame#profileFrame {
    background-color: transparent;
    border-bottom: 2px solid #1B1D3A;
}

QLabel#avatarLabel {
    background-color: #1B1D3A; 
    color: #FBEFD7;             
    border-radius: 30px;        
    font-size: 24px;
    font-weight: bold;
}

QLabel#userName {
    font-size: 16px;
    font-weight: bold;
    color: #1B1D3A;
}

QLabel#userRole {
    font-size: 12px;
    font-style: italic;
    color: #444466;
}

/* Sidebar Buttons */
QFrame#sidebar QPushButton {
    text-align: left;
    background-color: transparent;
    border: none;
    border-left: 4px solid transparent; 
    border-radius: 0px; 
    margin: 2px 0px;
    padding: 15px 25px;
    color: #1B1D3A;
    font-size: 14px;
    font-weight: 500;
}

QFrame#sidebar QPushButton:hover {
    background-color: #E6E0C8;
    border-left: 4px solid #1B1D3A; 
    font-weight: bold;
}

/* --- 4. CARDS & CONTAINERS --- */
QFrame#card {
    background-color: #FBEFD7; 
    border: 2px solid #1B1D3A; 
    border-radius: 12px;
}
QFrame#card:hover {
    background-color: #E6E0C8; 
}

QFrame#loginFrame {
    background-color: #FBEFD7;
    border: 2px solid #1B1D3A;
    border-radius: 15px;
}

/* --- 5. INPUT FIELDS --- */
QLineEdit, QComboBox, QDateEdit {
    background-color: #FBEFD7; 
    border: 2px solid #444466; 
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 14px;
    color: #1B1D3A;
    selection-background-color: #1B1D3A;
    selection-color: #FBEFD7;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
    border: 2px solid #1B1D3A;
    background-color: #FFFDF5; 
}

/* --- 6. BUTTONS --- */
QPushButton {
    border-radius: 8px;
    padding: 6px 15px;
    min-height: 25px;
    font-weight: 600;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QPushButton#accentButton {
    background-color: #1B1D3A;
    color: #FBEFD7;
    border: 2px solid #1B1D3A;
}
QPushButton#accentButton:hover {
    background-color: #2D3055;
}

QPushButton#secondaryButton {
    background-color: transparent;
    border: 2px solid #1B1D3A;
    color: #1B1D3A;
}
QPushButton#secondaryButton:hover {
    background-color: #1B1D3A;
    color: #FBEFD7;
}

QPushButton#deleteButton {
    background-color: #FBEFD7;
    color: #D32F2F;
    border: 2px solid #D32F2F;
}
QPushButton#deleteButton:hover {
    background-color: #D32F2F;
    color: #FBEFD7;
}

QPushButton#logoutButton {
    background-color: transparent;
    border: none;
    border-left: 4px solid transparent; 
    color: #D32F2F; 
    border-radius: 0px;
    padding: 15px 25px; 
    font-weight: bold;
    font-size: 14px;
    text-align: left; 
    margin: 2px 0px;
}
QPushButton#logoutButton:hover {
    background-color: #FBEFD7; 
    border-left: 4px solid #D32F2F; 
    font-weight: 800;
}

/* --- 7. TABLES --- */
QTableWidget {
    background-color: #FBEFD7;
    border: 2px solid #1B1D3A;
    border-radius: 8px;
    gridline-color: #444466; 
    padding: 5px;
    font-family: "Segoe UI", "Helvetica", sans-serif;
}

QTableWidget::item {
    border-bottom: 1px solid #444466;
    padding: 5px;
    color: #1B1D3A;
}

QTableWidget::item:selected {
    background-color: #1B1D3A;
    color: #FBEFD7;
}

QHeaderView::section {
    background-color: #1B1D3A;
    color: #FBEFD7;
    border: none;
    font-weight: bold;
    font-size: 12px;
    font-family: "Segoe UI", "Helvetica", sans-serif;
}

QHeaderView::section:horizontal {
    padding: 10px;
    text-transform: uppercase;
}

QHeaderView::section:vertical {
    padding: 0px 5px; 
    margin: 0px;
}

QTableWidget QTableCornerButton::section {
    background-color: #1B1D3A;
    border: none;
}
"""


def center_window(window, width, height):
    """Centers the PyQt6 window on the primary screen."""
    screen = QApplication.primaryScreen().geometry()
    x = (screen.width() - width) // 2
    y = (screen.height() - height) // 2
    window.setGeometry(x, y, width, height)


def generate_and_print_receipt_file(receipt_data, parent_widget=None):
    """
    Saves receipt data to a temporary file and triggers the system's print dialogue.
    FIXED: Added encoding='utf-8' to handle box-drawing and special characters.
    FIXED: Uses subprocess.Popen to avoid UI hanging or crashing.
    """
    try:
        # Create the temporary receipt file with UTF-8 encoding
        # This prevents the 'charmap' codec error with special symbols
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=".txt", encoding='utf-8') as temp_file:
            temp_file.write(receipt_data)
            temp_file_path = temp_file.name

        # Trigger OS-specific print command
        if sys.platform.startswith('win'):
            # Windows: Opens Notepad in print mode
            # Popen is used to run it asynchronously
            subprocess.Popen(['notepad', '/p', temp_file_path])
            QMessageBox.information(
                parent_widget,
                "Print Status",
                "Processing receipt... Sending to the default Windows printer."
            )

        elif sys.platform.startswith('darwin') or sys.platform.startswith('linux'):
            # Mac/Linux standard print command
            subprocess.run(['lp', temp_file_path], check=True)
            QMessageBox.information(
                parent_widget,
                "Print Status",
                "Receipt sent successfully to the default printer."
            )

    except FileNotFoundError:
        QMessageBox.critical(parent_widget, "System Error", "The print command tool was not found.")
    except Exception as e:
        QMessageBox.critical(parent_widget, "Print Error", f"An unexpected error occurred: {str(e)}")