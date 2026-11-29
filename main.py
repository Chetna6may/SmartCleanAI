
from pathlib import Path
from database.db import create_database
from agent.file_monitor import start_monitoring
from agent.duplicate_review import review_duplicates
from agent.storage_analytics import display_storage_analytics
from agent.cleanup_recommender import analyze_cleanup_candidates
from agent.decision_engine import show_decision_menu
from agent.scheduler import check_reminders
from image_engine.screenshot_detector import detect_screenshot

DOWNLOADS_FOLDER = Path.home() / "Downloads"
def detect_screenshot_menu():

    print("\n========== SCREENSHOT DETECTION ==========")

    image_path = input(
        "\nEnter the complete image path: "
    ).strip().strip('"')

    if not image_path:
        print("No file path provided.")
        return

    result = detect_screenshot(image_path)

    print("\nDetection Result:", result)


def display_menu():

    print("\n==========================================")
    print("             SMARTCLEAN AI")
    print("       Intelligent Storage Manager")
    print("==========================================")

    print("\n1. Start File Monitoring")
    print("2. Review Duplicate Images")
    print("3. View Storage Analytics")
    print("4. View Cleanup Recommendations")
    print("5. Review a File (Decision Engine)")
    print("6. Check File Reminders")
    print("7. Detect Screenshots")
    print("8. Exit")

    print("\n==========================================")


def main():

    create_database()

    while True:
        display_menu()

        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":

            print("\nStarting SmartClean AI File Monitor...")
            print("Monitoring Downloads folder:", DOWNLOADS_FOLDER)

            start_monitoring(DOWNLOADS_FOLDER)

        elif choice == "2":

            print("\nStarting Duplicate Image Review...")

            review_duplicates(DOWNLOADS_FOLDER)

        elif choice == "3":

            display_storage_analytics()

        elif choice == "4":

            analyze_cleanup_candidates()

        elif choice == "5":

            print("\n========== FILE DECISION ENGINE ==========")

            file_id = input(
                "Enter the File ID to review: "
            ).strip()

            if file_id.isdigit():

                show_decision_menu(int(file_id))

            else:

                print("Invalid File ID. Please enter a number.")

        elif choice == "6":

            check_reminders()

        elif choice == "7":

            detect_screenshot_menu()

        elif choice == "8":

            print("\nThank you for using SmartClean AI!")
            print("Exiting application...")
            break

        else:

            print("\nInvalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":

    main()
