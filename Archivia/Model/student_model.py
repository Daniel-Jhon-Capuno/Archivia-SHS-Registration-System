from database_manager import DatabaseManager
from mysql.connector import Error

class StudentModel(DatabaseManager):
    def get_all(self):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students ORDER BY registration_date DESC")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    def get_by_id(self, student_id):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students WHERE id = %s", (student_id,))
        student = cursor.fetchone()
        cursor.close()
        conn.close()
        return student

    def insert(self, data):
        conn = self.connect()
        cursor = conn.cursor()
        query = """INSERT INTO students (first_name, middle_initial, surname, suffix, birthdate, age, gender, 
                   contact_number, strand, email, grade_level, address, has_form137, has_birthcert, 
                   has_goodmorals, guardian_contact) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        cursor.execute(query, data)
        conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return True, last_id

    def update(self, data):
        conn = self.connect()
        cursor = conn.cursor()
        query = """UPDATE students SET first_name=%s, middle_initial=%s, surname=%s, suffix=%s, birthdate=%s, 
                   age=%s, gender=%s, contact_number=%s, strand=%s, email=%s, grade_level=%s, address=%s, 
                   has_form137=%s, has_birthcert=%s, has_goodmorals=%s, guardian_contact=%s WHERE id=%s"""
        cursor.execute(query, data)
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def delete(self, student_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def check_duplicate(self, first_name, surname, birthdate):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students WHERE first_name=%s AND surname=%s AND birthdate=%s", (first_name, surname, birthdate))
        exists = cursor.fetchone()[0] > 0
        cursor.close()
        conn.close()
        return exists