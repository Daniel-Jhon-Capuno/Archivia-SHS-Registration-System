from database_manager import DatabaseManager

class StrandModel(DatabaseManager):
    def get_status(self):
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM strand_status")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return data

    def update_lock(self, strand_name, is_locked):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("UPDATE strand_status SET is_locked = %s WHERE strand_name = %s", (is_locked, strand_name))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def increment_count(self, strand_name):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("UPDATE strand_status SET current_count = current_count + 1 WHERE strand_name = %s", (strand_name,))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    def recalculate_count(self, strand_name):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students WHERE strand = %s", (strand_name,))
        actual_count = cursor.fetchone()[0]
        cursor.execute("UPDATE strand_status SET current_count = %s WHERE strand_name = %s", (actual_count, strand_name))
        conn.commit()
        cursor.close()
        conn.close()
        return True