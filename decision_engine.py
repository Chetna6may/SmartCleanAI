
import sqlite3
import sys

from pathlib import Path
from datetime import datetime, timedelta
from send2trash import send2trash

# Locate the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db import DATABASE_PATH


def update_file_status(file_id, status, reminder_date=None):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE files
        SET review_status = ?,
            next_reminder_date = ?
        WHERE id = ?
    """, (status, reminder_date, file_id))

    connection.commit()
    connection.close()


def keep_forever(file_id):

    update_file_status(file_id, "kept_forever")

    print("\nFile marked as Keep Forever.")
    print("You will not receive reminders for this file again.")


def keep_for_six_months(file_id):

    next_date = (
        datetime.now() + timedelta(days=180)
    ).isoformat(timespec="seconds")

    update_file_status(file_id, "pending", next_date)

    print("\nFile will be reviewed again after 6 months.")


def remind_later(file_id, days):

    if days not in [7, 15, 30]:
        print("Invalid reminder period.")
        return

    next_date = (
        datetime.now() + timedelta(days=days)
    ).isoformat(timespec="seconds")

    update_file_status(file_id, "pending", next_date)

    print("\nReminder scheduled after", days, "days.")


def delete_file(file_id):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT file_name, file_path FROM files WHERE id = ?",
        (file_id,)
    )

    file = cursor.fetchone()
    connection.close()

    if file is None:
        print("\nFile ID not found.")
        return

    file_name, file_path = file
    actual_path = Path(file_path)

    print("\nFile selected for deletion:", file_name)

    if not actual_path.exists():
        print("The actual file does not exist.")
        print("Database record has not been changed.")
        return

    confirmation = input(
        "\nAre you sure you want to move this file "
        "to the Recycle Bin? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("\nDeletion cancelled.")
        return

    try:

        send2trash(str(actual_path))

        update_file_status(file_id, "deleted")

        print("\nFile successfully moved to Recycle Bin.")
        print("File name:", file_name)

    except Exception as error:

        print("\nCould not move file to Recycle Bin.")
        print("Error:", error)



def get_storage_recommendation(file_id):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT file_name, file_size, category,
               detected_date, review_status
        FROM files
        WHERE id = ?
    """, (file_id,))

    file = cursor.fetchone()
    connection.close()

    if file is None:
        print("File not found.")
        return

    file_name, file_size, category, detected_date, status = file

    print("\n========== SMART STORAGE RECOMMENDATION ==========")
    print("File:", file_name)
    print("Category:", category)
    print("Size:", round((file_size or 0) / 1024, 2), "KB")

    if status == "kept_forever":
        print("Recommendation: KEEP FOREVER")
        print("Reason: User marked this file as important.")
        return

    if status == "deleted":
        print("Recommendation: SKIP")
        print("Reason: File is already marked as deleted.")
        return

    try:
        age = (
            datetime.now() -
            datetime.fromisoformat(detected_date)
        ).days

    except (ValueError, TypeError):
        print("Recommendation: REVIEW")
        print("Reason: File date is unavailable.")
        return

    print("Age:", age, "days")

    if age < 7:
        recommendation = "KEEP"
        reason = "Recently detected file."

    elif age < 30:
        recommendation = "REVIEW"
        reason = "File has not been reviewed for some time."

    elif age < 90:
        recommendation = "CONSIDER REVIEWING"
        reason = "File has been stored for over 30 days."

    else:
        recommendation = "PRIORITY REVIEW"
        reason = "File has been stored for over 90 days."

    print("Recommendation:", recommendation)
    print("Reason:", reason)


def show_decision_menu(file_id):

    print("\n================================")
    print("       FILE DECISION MENU")
    print("================================")

    get_storage_recommendation(file_id)

    print("\n1. Keep Forever")
    print("2. Keep for 6 Months")
    print("3. Remind Later")
    print("4. Delete")

    choice = input("\nEnter your choice (1-4): ")

    if choice == "1":
        keep_forever(file_id)

    elif choice == "2":
        keep_for_six_months(file_id)

    elif choice == "3":

        print("\nChoose reminder period:")
        print("1. 7 Days")
        print("2. 15 Days")
        print("3. 30 Days")

        reminder_choice = input("Enter choice (1-3): ")

        reminder_days = {
            "1": 7,
            "2": 15,
            "3": 30
        }

        if reminder_choice in reminder_days:
            remind_later(file_id, reminder_days[reminder_choice])
        else:
            print("Invalid reminder choice.")

    elif choice == "4":
        delete_file(file_id)

    else:
        print("\nInvalid choice. Please try again.")


if __name__ == "__main__":

    file_id = input("Enter the File ID to review: ")

    if file_id.isdigit():
        show_decision_menu(int(file_id))
    else:
        print("Please enter a valid numeric File ID.")
