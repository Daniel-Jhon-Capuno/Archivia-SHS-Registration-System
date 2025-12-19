# admin_controller.py (Broadened Analytics Logic)

from Archivia.Model.model import Database
import pandas as pd
from datetime import datetime


class AdminController:
    def __init__(self):
        self.db = Database()
        self.current_user = {'id': None, 'username': None, 'type': None}

    def set_current_user_context(self, user_data):
        self.current_user = user_data

    # --- ADVANCED ANALYTICS & METRICS ---

    def get_comprehensive_analytics(self, start_date=None, end_date=None):
        """
        Calculates advanced metrics for the dashboard.
        Broadened to capture 'Update' and 'Management' logs for staff activity.
        """
        all_students = self.db.get_all_students()
        logs = self.db.get_activity_logs()

        if not all_students:
            return {
                "total_students": 0,
                "doc_completion_rate": 0,
                "age_distribution": {},
                "staff_activity": {}
            }

        # Convert to DataFrame
        df_students = pd.DataFrame(all_students)
        df_students['registration_date'] = pd.to_datetime(df_students['registration_date'])

        # Apply Date Filters
        if start_date and end_date:
            mask = (df_students['registration_date'].dt.date >= start_date) & \
                   (df_students['registration_date'].dt.date <= end_date)
            df_students = df_students.loc[mask]

        if df_students.empty:
            return {"total_students": 0, "age_distribution": {}, "staff_activity": {}}

        total_count = len(df_students)

        # 1. Document Completion Rate (HCI Metric)
        completed_docs = df_students[
            (df_students['has_form137'] == True) &
            (df_students['has_birthcert'] == True) &
            (df_students['has_goodmorals'] == True)
            ]
        doc_completion_rate = (len(completed_docs) / total_count) * 100

        # 2. Age Distribution (For the Dashboard Graph)
        # Use .to_dict() but ensure we cast keys to native Python ints for JSON/Matplotlib
        age_dist = df_students['age'].value_counts().sort_index().to_dict()
        formatted_age_dist = {int(k): int(v) for k, v in age_dist.items()}

        # 3. Most Active Staff Member (BROADENED)
        staff_activity = {}
        if logs:
            df_logs = pd.DataFrame(logs)
            # We now count more than just 'Registration' to avoid N/A
            valid_actions = ["Registration", "Update", "User Management", "Deletion", "Strand Control"]
            active_logs = df_logs[df_logs['activity_type'].isin(valid_actions)]

            if not active_logs.empty:
                staff_activity = active_logs['username'].value_counts().to_dict()

        return {
            "total_students": total_count,
            "doc_completion_rate": doc_completion_rate,
            "age_distribution": formatted_age_dist,
            "staff_activity": staff_activity
        }

    # --- REPORTING & LOG RETRIEVAL ---

    def get_strand_counts_df(self):
        """Fetches student data and returns a Pandas Series of strand counts."""
        expected_strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']
        for strand in expected_strands:
            self.db.recalculate_strand_count(strand)  #

        students = self.db.get_all_students()
        if not students:
            return pd.Series(dtype=int)

        df = pd.DataFrame(students)
        return df['strand'].value_counts()

    def get_system_activity_logs(self):
        return self.db.get_activity_logs()

    def get_system_login_history(self):
        return self.db.get_login_history()

    # --- STRAND CONTROL ---

    def get_strand_status_controller(self):
        expected_strands = ['STEM', 'ABM', 'TVL', 'GAS', 'HUMSS', 'Arts and Design']
        for strand in expected_strands:
            self.db.recalculate_strand_count(strand)
        return self.db.get_strand_status()

    def update_strand_lock_status_controller(self, strand_name, is_locked):
        user_id = self.current_user.get('id')
        username = self.current_user.get('username') or "System"
        lock_action = "Locked" if is_locked else "Opened"
        self.db.log_activity(user_id, username, "Strand Control",
                             f"{lock_action} registration for strand: {strand_name}.")
        return self.db.update_strand_lock_status(strand_name, is_locked)