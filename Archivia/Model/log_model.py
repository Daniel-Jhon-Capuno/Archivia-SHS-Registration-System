from database_manager import DatabaseManager

class LogModel(DatabaseManager):
    def log_activity(self, user_id, username, activity_type, description):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO activity_logs (user_id, username, activity_type, description) VALUES (%s, %s, %s, %s)", 
                       (user_id, username, activity_type, description))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def get_activity_logs(self):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM activity_logs ORDER BY timestamp DESC")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    def record_login(self, user_id, username):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO login_history (user_id, username) VALUES (%s, %s)", (user_id, username))
        conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return last_id

    def record_logout(self, session_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("UPDATE login_history SET logout_time = CURRENT_TIMESTAMP WHERE session_id = %s", (session_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def get_login_history(self):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM login_history ORDER BY login_time DESC")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data