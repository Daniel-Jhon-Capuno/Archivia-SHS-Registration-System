# Archivia/Model/model.py
from student_model import StudentModel
from user_model import UserModel
from log_model import LogModel
from strand_model import StrandModel

class Database:
    def __init__(self):
        # We initialize all specialized models
        self.student_db = StudentModel()
        self.user_db = UserModel()
        self.log_db = LogModel()
        self.strand_db = StrandModel()
        self.is_initialized = True

    # --- Student Methods ---
    def insert_student_and_get_id(self, data): return self.student_db.insert(data)
    def update_student(self, data): return self.student_db.update(data)
    def get_all_students(self): return self.student_db.get_all()
    def get_student_by_id(self, sid): return self.student_db.get_by_id(sid)
    def delete_student(self, sid): return self.student_db.delete(sid)
    def check_for_duplicate_student(self, fn, sn, bd): return self.student_db.check_duplicate(fn, sn, bd)

    # --- User Methods ---
    def insert_user(self, u, p, t): return self.user_db.insert(u, p, t)
    def get_user_credentials(self, u): return self.user_db.get_credentials(u)
    def get_all_users(self): return self.user_db.get_all()
    def update_user(self, i, u, p, t): return self.user_db.update(i, u, p, t)
    def delete_user(self, i): return self.user_db.delete(i)

    # --- Log Methods ---
    def log_activity(self, i, u, a, d): return self.log_db.log_activity(i, u, a, d)
    def get_activity_logs(self): return self.log_db.get_activity_logs()
    def record_login(self, i, u): return self.log_db.record_login(i, u)
    def record_logout(self, s): return self.log_db.record_logout(s)
    def get_login_history(self): return self.log_db.get_login_history()

    # --- Strand Methods ---
    def get_strand_status(self): return self.strand_db.get_status()
    def update_strand_lock_status(self, n, l): return self.strand_db.update_lock(n, l)
    def increment_strand_count(self, n): return self.strand_db.increment_count(n)
    def recalculate_strand_count(self, n): return self.strand_db.recalculate_count(n)

    def connect(self): return self.student_db.connect()