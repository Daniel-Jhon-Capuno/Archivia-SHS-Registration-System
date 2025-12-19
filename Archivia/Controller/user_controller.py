# user_controller.py (Placed in /Archivia/Controller)

from Model.model import Database
from datetime import datetime


class UserController:
    def __init__(self):
        self.db = Database()
        self.current_user = {'id': None, 'username': None, 'type': None}
        self.current_session_id = None

    def authenticate_user(self, user_type, username, password):
        """Authenticates user against the database and starts a session."""
        user_data = self.db.get_user_credentials(username)

        if not user_data:
            return False, f"User '{username}' not found.", self.current_user

        db_password = user_data['password']
        db_type = user_data['user_type']
        user_id = user_data['id']

        if password == db_password and user_type == db_type:
            self.current_user['id'] = user_id
            self.current_user['username'] = username
            self.current_user['type'] = user_type

            session_id = self.db.record_login(user_id, username)
            self.current_session_id = session_id
            self.db.log_activity(user_id, username, "Login", "Successful user login.")
            return True, "Login successful.", self.current_user
        else:
            return False, f"Invalid credentials for {user_type}.", self.current_user

    def logout_user(self):
        if self.current_session_id is not None:
            self.db.record_logout(self.current_session_id)
            if self.current_user['id']:
                self.db.log_activity(self.current_user['id'], self.current_user['username'], "Logout",
                                     "User logged out.")

        self.current_user = {'id': None, 'username': None, 'type': None}
        self.current_session_id = None

    def register_new_user(self, username, password, user_type):
        if not (username and password and user_type in ['Admin', 'Staff']):
            return False, "All fields are required."

        # ENHANCED PASSWORD VALIDATION
        if len(password) < 8:
            return False, "Password must be at least 8 characters long."

        if not any(char.isupper() for char in password):
            return False, "Password must contain at least one uppercase letter."

        if not any(char.islower() for char in password):
            return False, "Password must contain at least one lowercase letter."

        if not any(char.isdigit() for char in password):
            return False, "Password must contain at least one number."

        success = self.db.insert_user(username, password, user_type)
        if success and self.current_user['id']:
            self.db.log_activity(self.current_user['id'], self.current_user['username'], "User Management",
                                 f"Created user: {username}")

        return (True, f"User '{username}' created.") if success else (False, "Username already exists.")

    def get_all_users(self):
        return self.db.get_all_users()

    # --- UPDATE AND DELETE LOGIC ---

    def update_user(self, user_id, username, password, user_type):
        """Updates user details in the database."""
        if not username:
            return False, "Username cannot be empty."

        # If password is provided (not empty), validate it
        if password and password.strip():
            if len(password) < 8:
                return False, "Password must be at least 8 characters long."

            if not any(char.isupper() for char in password):
                return False, "Password must contain at least one uppercase letter."

            if not any(char.islower() for char in password):
                return False, "Password must contain at least one lowercase letter."

            if not any(char.isdigit() for char in password):
                return False, "Password must contain at least one number."

        try:
            cursor = self.db.connection.cursor()

            # If password is empty, don't update it
            if password and password.strip():
                query = "UPDATE users SET username = %s, password = %s, user_type = %s WHERE id = %s"
                cursor.execute(query, (username, password, user_type, user_id))
            else:
                query = "UPDATE users SET username = %s, user_type = %s WHERE id = %s"
                cursor.execute(query, (username, user_type, user_id))

            self.db.connection.commit()
            cursor.close()

            if self.current_user['id']:
                self.db.log_activity(self.current_user['id'], self.current_user['username'],
                                     "User Management", f"Updated user ID {user_id} ({username})")
            return True, "User updated successfully."
        except Exception as e:
            return False, f"Update failed: {str(e)}"

    def delete_user(self, user_id):
        """Removes user from the database."""
        try:
            cursor = self.db.connection.cursor()
            query = "DELETE FROM users WHERE id = %s"
            cursor.execute(query, (user_id,))
            self.db.connection.commit()
            cursor.close()

            if self.current_user['id']:
                self.db.log_activity(self.current_user['id'], self.current_user['username'],
                                     "User Management", f"Deleted user ID {user_id}")
            return True, "User removed successfully."
        except Exception as e:
            return False, f"Deletion failed: {str(e)}"