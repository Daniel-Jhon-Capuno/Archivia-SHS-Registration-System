# student_controller.py

from Archivia.Model.model import Database
from datetime import datetime


class StudentController:
    """
    Handles all business logic regarding Student Data.
    Acts as the bridge between the View (Forms) and the Model (Database).
    """

    def __init__(self):
        self.db = Database()
        # Context for Audit Logging
        self.current_user = {'id': None, 'username': None, 'type': None}

    def set_current_user_context(self, user_data):
        """Sets the current logged-in user to tag actions in the audit log."""
        self.current_user = user_data

    def validate_date(self, date_string):
        """Validates if the date string matches MM/DD/YYYY format."""
        try:
            datetime.strptime(date_string, "%m/%d/%Y")
            return True
        except ValueError:
            return False

    def validate_and_prepare_data(self, data):
        """
        Validates all form inputs and prepares the data tuple for the database.
        Returns: (IsValid, DataTuple_or_ErrorMessage)
        """
        # 1. Extract Data from Dictionary
        first_name = data.get('first_name')
        middle_initial = data.get('middle_initial')
        surname = data.get('surname')
        suffix = data.get('suffix')
        birthdate = data.get('birthdate')
        age = data.get('age')
        gender = data.get('gender')
        contact = data.get('contact')
        strand = data.get('strand')
        grade = data.get('grade')
        email = data.get('email')
        address = data.get('address')
        guardian_contact = data.get('guardian_contact')

        # Boolean flags for documents
        has_form137 = data.get('has_form137')
        has_birthcert = data.get('has_birthcert')
        has_goodmorals = data.get('has_goodmorals')

        # 2. REQUIRED FIELDS CHECK
        if not (first_name and surname and age and contact and email):
            return False, "Critical Error: Please fill in all required fields (Name, Age, Contact, Email)."

        # 3. DROPDOWN VALIDATION
        if strand == "Strand" or not strand:
            return False, "Validation Error: Please select a valid Senior High Strand."

        if grade == "Grade Level" or not grade:
            return False, "Validation Error: Please select a valid Grade Level (11 or 12)."

        if gender == "Select Gender" or not gender:
            return False, "Validation Error: Please select a valid Gender."

        # 4. FORMAT VALIDATION
        if "@" not in email:
            return False, "Validation Error: Invalid Email Address format."

        # ENHANCED CONTACT NUMBER VALIDATION
        if not contact.isdigit():
            return False, "Validation Error: Contact Number must contain only digits."

        if len(contact) != 11:
            return False, "Validation Error: Contact Number must be exactly 11 digits (e.g., 09171234567)."

        # GUARDIAN CONTACT VALIDATION (if provided)
        if guardian_contact and guardian_contact.strip():
            if not guardian_contact.isdigit():
                return False, "Validation Error: Guardian Contact Number must contain only digits."

            if len(guardian_contact) != 11:
                return False, "Validation Error: Guardian Contact Number must be exactly 11 digits (e.g., 09171234567)."

        if not self.validate_date(birthdate):
            return False, "Validation Error: Invalid Date format. Use MM/DD/YYYY."

        # 5. DATA CONVERSION
        try:
            # Convert UI Date (MM/DD/YYYY) to MySQL Date (YYYY-MM-DD)
            mysql_date = datetime.strptime(birthdate, "%m/%d/%Y").strftime("%Y-%m-%d")
            age_int = int(age)
            grade_int = int(grade)
        except ValueError as e:
            return False, f"Data Processing Error: {str(e)}"

        # 6. DUPLICATE CHECK (Business Rule)
        # Prevents double registration of the same person
        if self.db.check_for_duplicate_student(first_name, surname, mysql_date):
            return False, f"Duplicate Error: Student '{first_name} {surname}' is already registered."

        # 7. STRAND CAPACITY CHECK (Business Rule)
        # Checks if the strand is locked or full
        status_list = self.db.get_strand_status()
        curr_status = next((s for s in status_list if s['strand_name'] == strand), None)

        if curr_status:
            if curr_status['is_locked']:
                return False, f"Enrollment Error: The strand '{strand}' is currently LOCKED by Admin."

            if curr_status['current_count'] >= curr_status['capacity']:
                return False, f"Capacity Error: The strand '{strand}' is FULL ({curr_status['current_count']}/{curr_status['capacity']})."

        # 8. PREPARE TUPLE FOR DATABASE
        # CRITICAL: The order here must match the INSERT statement in model.py exactly.
        prepared_data = (
            first_name,
            middle_initial or None,
            surname,
            suffix or None,
            mysql_date,
            age_int,
            gender,
            str(contact),
            strand,
            email,
            grade_int,
            address,
            has_form137,
            has_birthcert,
            has_goodmorals,
            str(guardian_contact) if guardian_contact else None
        )

        return True, prepared_data

    def register_student(self, raw_data):
        """
        Orchestrates the registration process:
        1. Validates Data
        2. Inserts into DB
        3. Updates Strand Count
        4. Logs Activity
        """
        # Step 1: Validate
        valid, result = self.validate_and_prepare_data(raw_data)
        if not valid:
            return False, result  # Return error message

        prepared_data = result
        strand_name = prepared_data[8]  # Extract strand from prepared tuple

        # Step 2: Insert into Database
        success, last_id = self.db.insert_student_and_get_id(prepared_data)

        if success:
            # Step 3: Increment Strand Count
            self.db.increment_strand_count(strand_name)

            # Step 4: Audit Log
            if self.current_user['id']:
                self.db.log_activity(
                    self.current_user['id'],
                    self.current_user['username'],
                    "Registration",
                    f"Registered Student ID {last_id}: {raw_data['surname']}, {raw_data['first_name']} ({strand_name})"
                )

            # Return success and the new student object (for UI update)
            return True, self.db.get_student_by_id(last_id)
        else:
            return False, "Database Error: Failed to insert student record."

    def update_student_record(self, student_id, raw_data):
        """
        Updates an existing student record.
        Requires less validation than registration (no duplicate check needed usually).
        """
        # Extract data
        contact = raw_data.get('contact')
        guardian_contact = raw_data.get('guardian_contact')

        # Basic validation for update
        if not self.validate_date(raw_data.get('birthdate')):
            return False, "Invalid Date Format."

        # CONTACT NUMBER VALIDATION FOR UPDATE
        if contact:
            if not contact.isdigit():
                return False, "Contact Number must contain only digits."

            if len(contact) != 11:
                return False, "Contact Number must be exactly 11 digits (e.g., 09171234567)."

        # GUARDIAN CONTACT VALIDATION FOR UPDATE
        if guardian_contact and guardian_contact.strip():
            if not guardian_contact.isdigit():
                return False, "Guardian Contact Number must contain only digits."

            if len(guardian_contact) != 11:
                return False, "Guardian Contact Number must be exactly 11 digits (e.g., 09171234567)."

        try:
            mysql_date = datetime.strptime(raw_data['birthdate'], "%m/%d/%Y").strftime("%Y-%m-%d")
            age_int = int(raw_data['age'])
            grade_int = int(raw_data['grade'])
        except ValueError:
            return False, "Error converting numbers or dates."

        # Prepare Tuple for UPDATE query
        prepared_data = (
            raw_data.get('first_name'),
            raw_data.get('middle_initial') or None,
            raw_data.get('surname'),
            raw_data.get('suffix') or None,
            mysql_date,
            age_int,
            raw_data.get('gender'),
            str(raw_data.get('contact')),
            raw_data.get('strand'),
            raw_data.get('email'),
            grade_int,
            raw_data.get('address'),
            raw_data.get('has_form137'),
            raw_data.get('has_birthcert'),
            raw_data.get('has_goodmorals'),
            str(raw_data.get('guardian_contact')) if raw_data.get('guardian_contact') else None,
            student_id  # WHERE id = %s
        )

        # Execute Update
        if self.db.update_student(prepared_data):
            # Log the action
            if self.current_user['id']:
                self.db.log_activity(
                    self.current_user['id'],
                    self.current_user['username'],
                    "Update",
                    f"Updated record for Student ID {student_id}"
                )
            return True, "Student record updated successfully."

        return False, "Database Error: Failed to update record."

    # --- Passthrough Methods (View -> Controller -> Model) ---

    def get_all_students(self):
        """Retrieves list of all students."""
        return self.db.get_all_students()

    def get_student_by_id(self, student_id):
        """Retrieves a specific student."""
        return self.db.get_student_by_id(student_id)

    def delete_student(self, student_id):
        """
        Deletes a student and logs the action.
        """
        # First, get student data for the log
        student = self.db.get_student_by_id(student_id)
        student_name = f"{student['surname']}, {student['first_name']}" if student else "Unknown"
        strand_name = student['strand'] if student else None

        success = self.db.delete_student(student_id)

        if success:
            # Recalculate strand count to ensure accuracy
            if strand_name:
                self.db.recalculate_strand_count(strand_name)

            if self.current_user['id']:
                self.db.log_activity(
                    self.current_user['id'],
                    self.current_user['username'],
                    "Deletion",
                    f"Deleted Student ID {student_id} ({student_name})"
                )
        return success

    def get_incomplete_document_count(self):
        """
        Returns the count of students who have missing documents.
        Used for the Dashboard Notification/Badge.
        """
        students = self.db.get_all_students()
        count = 0
        for s in students:
            # Check if any of the 3 docs are False
            if not (s['has_form137'] and s['has_birthcert'] and s['has_goodmorals']):
                count += 1
        return count