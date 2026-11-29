
import sqlite3
import sys
from pathlib import Path

# Project root path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from database.db import DATABASE_PATH


# Step 1: Retrieve storage information from database
def get_storage_data():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    # Total number of active files
    cursor.execute("""
        SELECT COUNT(*)
        FROM files
        WHERE review_status != 'deleted'
    """)

    total_files = cursor.fetchone()[0]

    # Total storage occupied
    cursor.execute("""
        SELECT COALESCE(SUM(file_size), 0)
        FROM files
        WHERE review_status != 'deleted'
    """)

    total_size = cursor.fetchone()[0]

    # Category-wise file count and storage
    cursor.execute("""
        SELECT category,
               COUNT(*),
               COALESCE(SUM(file_size), 0)
        FROM files
        WHERE review_status != 'deleted'
        GROUP BY category
        ORDER BY SUM(file_size) DESC
    """)

    category_data = cursor.fetchall()

    # Five largest files
    cursor.execute("""
        SELECT file_name, file_size, category
        FROM files
        WHERE review_status != 'deleted'
        ORDER BY file_size DESC
        LIMIT 5
    """)

    largest_files = cursor.fetchall()

    connection.close()

    return total_files, total_size, category_data, largest_files


# Step 2: Display storage analytics
def display_storage_analytics():

    total_files, total_size, category_data, largest_files = get_storage_data()

    print("\n==========================================")
    print("          SMARTCLEAN AI ANALYTICS")
    print("==========================================")

    # Overall storage summary
    print("\n========== STORAGE SUMMARY ==========")

    print("Total Active Files:", total_files)

    print("Total Storage:",
          round(total_size / (1024 * 1024), 2), "MB")

    print("Total Storage:",
          round(total_size / 1024, 2), "KB")

    # Category-wise analytics
    print("\n========== CATEGORY-WISE ANALYTICS ==========")

    if category_data:

        for category, count, size in category_data:

            print("\nCategory:", category)
            print("Number of Files:", count)
            print("Storage Used:", round(size / 1024, 2), "KB")

    else:

        print("No category data available.")

    # Largest files
    print("\n========== TOP 5 LARGEST FILES ==========")

    if largest_files:

        for file_name, file_size, category in largest_files:

            print("\nFile:", file_name)
            print("Category:", category)
            print("Size:", round((file_size or 0) / 1024, 2), "KB")

    else:

        print("No files available.")

    print("\n==========================================")
    print("       ANALYTICS COMPLETED")
    print("==========================================")


# Step 3: Run analytics
if __name__ == "__main__":

    display_storage_analytics()
