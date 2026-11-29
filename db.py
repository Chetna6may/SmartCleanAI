
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta


# Database location
DATABASE_PATH = Path(__file__).parent / "smartclean.db"


# Create database and files table
def create_database():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            file_path TEXT UNIQUE NOT NULL,
            extension TEXT,
            file_size REAL,
            category TEXT,
            detected_date TEXT,
            modified_date TEXT,
            review_status TEXT DEFAULT 'pending',
            next_reminder_date TEXT
        )
    """)

    # Add missing columns to older databases
    cursor.execute("PRAGMA table_info(files)")

    existing_columns = [
        column[1] for column in cursor.fetchall()
    ]

    if "review_status" not in existing_columns:

        cursor.execute("""
            ALTER TABLE files
            ADD COLUMN review_status TEXT DEFAULT 'pending'
        """)

    if "next_reminder_date" not in existing_columns:

        cursor.execute("""
            ALTER TABLE files
            ADD COLUMN next_reminder_date TEXT
        """)

    connection.commit()
    connection.close()

    print("SmartClean AI database created successfully!")


# Save file information
def save_file(
    file_name,
    file_path,
    extension,
    file_size,
    category,
    detected_date,
    modified_date
):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO files (
            file_name,
            file_path,
            extension,
            file_size,
            category,
            detected_date,
            modified_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        file_name,
        str(file_path),
        extension,
        file_size,
        category,
        detected_date,
        modified_date
    ))

    connection.commit()
    connection.close()

    print("File information saved to database:", file_name)


# Retrieve all saved files
def get_all_files():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM files
        ORDER BY id DESC
    """)

    files = cursor.fetchall()

    connection.close()

    return files


# Count files in each category
def get_category_counts():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT category, COUNT(*)
        FROM files
        WHERE review_status != 'deleted'
        GROUP BY category
    """)

    counts = cursor.fetchall()

    connection.close()

    return counts


# Count total active files
def get_total_files():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM files
        WHERE review_status != 'deleted'
    """)

    total = cursor.fetchone()[0]

    connection.close()

    return total


# Calculate the age of a file in days
def get_file_age(detected_date):

    try:

        detected = datetime.fromisoformat(detected_date)
        age = datetime.now() - detected

        return age.days

    except (ValueError, TypeError):

        return 0


# Find files that are at least 7 days old
def get_files_due_for_review():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cutoff_date = (
        datetime.now() - timedelta(days=7)
    ).isoformat(timespec="seconds")

    current_date = datetime.now().isoformat(
        timespec="seconds"
    )

    cursor.execute("""
        SELECT *
        FROM files
        WHERE review_status = 'pending'
        AND detected_date <= ?
        AND (
            next_reminder_date IS NULL
            OR next_reminder_date <= ?
        )
        ORDER BY detected_date ASC
    """, (cutoff_date, current_date))

    files = cursor.fetchall()

    connection.close()

    return files


# Mark a file as deleted after moving it to Recycle Bin
def mark_file_deleted(file_path):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    try:

        cursor.execute("""
            UPDATE files
            SET review_status = 'deleted'
            WHERE file_path = ?
        """, (str(file_path),))

        connection.commit()

        updated_rows = cursor.rowcount

        return updated_rows > 0

    finally:

        connection.close()


# Display file history and age
if __name__ == "__main__":

    create_database()

    print("\n========== FILE HISTORY ==========")

    files = get_all_files()

    if not files:

        print("No files found.")

    else:

        for file in files:

            age = get_file_age(file[6])

            print("\nFile ID:", file[0])
            print("File Name:", file[1])
            print("Category:", file[5])
            print("Age:", age, "days")
            print("Review Status:", file[8])

    print("\n========== CATEGORY SUMMARY ==========")

    for category, count in get_category_counts():

        print(category, ":", count)

    print("\nTotal Active Files:", get_total_files())

    print("\n========== FILES DUE FOR REVIEW ==========")

    due_files = get_files_due_for_review()

    if not due_files:

        print("No files are due for review yet.")

    else:

        for file in due_files:

            print("Review required:", file[1])

    print("\nTotal files due for review:", len(due_files))
