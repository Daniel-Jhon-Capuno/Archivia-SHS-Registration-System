from database_manager import DatabaseManager

class UserModel(DatabaseManager):
    def get_credentials(self, username):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, password, user_type FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user

    def get_all(self):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, username, user_type FROM users")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    def insert(self, username, password, user_type):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password, user_type) VALUES (%s, %s, %s)", (username, password, user_type))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def update(self, user_id, username, password, user_type):
        conn = self.connect()
        cursor = conn.cursor()
        if password and password.strip():
            query = "UPDATE users SET username=%s, password=%s, user_type=%s WHERE id=%s"
            cursor.execute(query, (username, password, user_type, user_id))
        else:
            query = "UPDATE users SET username=%s, user_type=%s WHERE id=%s"
            cursor.execute(query, (username, user_type, user_id))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def delete(self, user_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True