import mysql.connector
from mysql.connector import Error

class DatabaseManager:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "archivia_db"
        self.initialize_db()

    def connect(self):
        try:
            return mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
        except Error as e:
            print(f"Database Connection Error: {e}")
            return None

    def initialize_db(self):
        try:
            conn = mysql.connector.connect(host=self.host, user=self.user, password=self.password)
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            conn.commit()
            cursor.close()
            conn.close()
            self.create_tables()
        except Error as e:
            print(f"Critical Initialization Error: {e}")

    def create_tables(self):
        conn = self.connect()
        if not conn: return
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    first_name VARCHAR(100) NOT NULL,
                    middle_initial VARCHAR(10),
                    surname VARCHAR(100) NOT NULL,
                    suffix VARCHAR(20),
                    birthdate DATE NOT NULL,
                    age INT NOT NULL,
                    gender VARCHAR(20),
                    contact_number VARCHAR(20) NOT NULL,
                    strand VARCHAR(50) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    grade_level INT NOT NULL,
                    address VARCHAR(255),
                    guardian_contact VARCHAR(20),
                    has_form137 BOOLEAN DEFAULT FALSE,
                    has_birthcert BOOLEAN DEFAULT FALSE,
                    has_goodmorals BOOLEAN DEFAULT FALSE,
                    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(100) UNIQUE NOT NULL,
                    password VARCHAR(100) NOT NULL,
                    user_type VARCHAR(20) NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS activity_logs (
                    log_id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    username VARCHAR(100) NOT NULL,
                    activity_type VARCHAR(50) NOT NULL,
                    description TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS login_history (
                    session_id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    username VARCHAR(100) NOT NULL,
                    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    logout_time TIMESTAMP NULL DEFAULT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS strand_status (
                    strand_name VARCHAR(50) PRIMARY KEY,
                    current_count INT DEFAULT 0,
                    capacity INT DEFAULT 500,
                    is_locked BOOLEAN DEFAULT FALSE
                )
            """)
            cursor.execute("SELECT COUNT(*) FROM strand_status")
            if cursor.fetchone()[0] == 0:
                for s in ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']:
                    cursor.execute("INSERT INTO strand_status (strand_name) VALUES (%s)", (s,))
            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO users (username, password, user_type) VALUES (%s, %s, %s)", ("Admin", "Admin", "Admin"))
            conn.commit()
            cursor.close()
            conn.close()
        except Error as e:
            print(f"Table Creation Error: {e}")