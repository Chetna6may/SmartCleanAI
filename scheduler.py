
import time
import sqlite3
import sys

from pathlib import Path
from datetime import datetime, timedelta

# Locate the main project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db import (
    create_database,
    get_files_due_for_review,
    get_file_age,
    DATABASE_PATH
)

from notifications.notifier import send_notification


# Check for reminders every 60 seconds
CHECK_INTERVAL = 60


def mark_reminder_shown(file_id):

    # Remind again tomorrow
    next_date = (
        datetime.now() + timedelta(days=1)
    ).isoformat(timespec="seconds")

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE files
        SET next_reminder_date = ?
        WHERE id = ?
    """, (next_date, file_id))

    connection.commit()
    connection.close()


def check_reminders():

    due_files = get_files_due_for_review()

    if not due_files:
        print("\nNo files are due for review yet.")
        return

    print("\n================================")
    print("      SMARTCLEAN AI REMINDER")
    print("================================")

    for file in due_files:

        file_id = file[0]
        file_name = file[1]
        file_path = file[2]
        category = file[5]
        detected_date = file[6]

        age = get_file_age(detected_date)

        print("\n[FILE REVIEW REQUIRED]")

        print("File ID:", file_id)
        print("File Name:", file_name)
        print("Category:", category)
        print("Age:", age, "days")
        print("Location:", file_path)

        print("\nPlease review this file.")

        # Send Windows desktop notification
        message = (
            f"{file_name} needs review. "
            f"Stored for {age} days."
        )

        send_notification(
            "SmartClean AI - File Review Reminder",
            message
        )

        # Schedule next reminder for tomorrow
        mark_reminder_shown(file_id)


def start_scheduler():

    create_database()

    print("================================")
    print("      SMARTCLEAN AI SCHEDULER")
    print("================================")

    print("Checking files for 7-day reminders...")
    print("Next check in", CHECK_INTERVAL, "seconds.")
    print("Press CTRL + C to stop.")

    try:

        while True:

            check_reminders()

            time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:

        print("\nScheduler stopped.")


if __name__ == "__main__":

    start_scheduler()
