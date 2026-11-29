
import sqlite3
import sys
from pathlib import Path
from datetime import datetime

# Project root path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from database.db import DATABASE_PATH


# Step 1: Retrieve files from database
def get_cleanup_candidates():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, file_name, file_path, file_size,
               category, detected_date, review_status
        FROM files
        WHERE review_status != 'deleted'
        ORDER BY file_size DESC
    """)

    files = cursor.fetchall()
    connection.close()

    return files


# Step 2: Analyze files and generate recommendations
def analyze_cleanup_candidates():

    files = get_cleanup_candidates()

    print("\n========== SMART CLEANUP RECOMMENDATIONS ==========")

    if not files:
        print("No files available for cleanup review.")
        return

    for file in files:

        file_id, file_name, file_path, file_size, category, detected_date, status = file

        try:
            age = (
                datetime.now() -
                datetime.fromisoformat(detected_date)
            ).days

        except (ValueError, TypeError):
            age = None

        print("\n--------------------------------")
        print("File ID:", file_id)
        print("File:", file_name)
        print("Category:", category)
        print("Size:", round((file_size or 0) / 1024, 2), "KB")
        print("Review Status:", status)

        if age is None:

            print("Age: Unavailable")
            print("Recommendation: REVIEW")
            print("Reason: File date is unavailable.")

        else:

            print("Age:", age, "days")

            if age >= 90 and (file_size or 0) >= 1024 * 1024:

                print("Recommendation: PRIORITY REVIEW")
                print("Reason: Large file stored for over 90 days.")

            elif age >= 90:

                print("Recommendation: REVIEW")
                print("Reason: File has been stored for over 90 days.")

            elif age >= 30:

                print("Recommendation: REVIEW")
                print("Reason: File has been stored for over 30 days.")

            else:

                print("Recommendation: KEEP")
                print("Reason: File is relatively recent.")

    print("\n========== ANALYSIS COMPLETED ==========")
    print("No files were deleted or moved.")


# Step 3: Run the recommender
if __name__ == "__main__":

    analyze_cleanup_candidates()
