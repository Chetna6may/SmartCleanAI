
import time
import sys
from pathlib import Path
from datetime import datetime

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db import create_database, save_file
from agent.file_classifier import classify_file


TEMP_EXTENSIONS = [
    ".tmp",
    ".crdownload",
    ".part",
    ".download",
    ".partial"
]


class FileMonitor(FileSystemEventHandler):

    def __init__(self):
        self.processed_files = set()

    def on_created(self, event):

        if event.is_directory:
            return

        self.process_file(event.src_path)

    def on_moved(self, event):

        if event.is_directory:
            return

        self.process_file(event.dest_path)

    def process_file(self, file_path):

        file_path = Path(file_path)

        # Ignore temporary download files
        if file_path.suffix.lower() in TEMP_EXTENSIONS:
            return

        # Ignore Microsoft Office temporary files
        if file_path.name.startswith("~$"):
            return

        # Avoid processing the same path multiple times
        file_key = str(file_path.resolve())

        if file_key in self.processed_files:
            return

        # Wait until the file is completely downloaded
        if not self.wait_until_complete(file_path):
            print("\nFile could not be processed:", file_path.name)
            return

        try:
            file_details = file_path.stat()

            # Store file size in BYTES in the database
            file_size_bytes = file_details.st_size

            # Convert to KB only for display
            file_size_kb = file_size_bytes / 1024

            detected_date = datetime.now().isoformat(timespec="seconds")

            modified_date = datetime.fromtimestamp(
                file_details.st_mtime
            ).isoformat(timespec="seconds")

            category = classify_file(file_path)

            print("\n========== NEW FILE DETECTED ==========")
            print("File Name:", file_path.name)
            print("Extension:", file_path.suffix)
            print("Size:", round(file_size_kb, 2), "KB")
            print("Category:", category)
            print("Detected Date:", detected_date)
            print("Modified Date:", modified_date)

            # Save file size in BYTES
            save_file(
                file_name=file_path.name,
                file_path=file_path,
                extension=file_path.suffix,
                file_size=file_size_bytes,
                category=category,
                detected_date=detected_date,
                modified_date=modified_date
            )

            self.processed_files.add(file_key)

        except FileNotFoundError:
            print("\nFile no longer exists:", file_path)

        except Exception as error:
            print("\nError processing file:", file_path.name)
            print("Error:", error)

    def wait_until_complete(self, file_path):

        previous_size = -1
        stable_count = 0

        for attempt in range(60):

            if not file_path.exists():
                time.sleep(1)
                continue

            try:
                current_size = file_path.stat().st_size

                if current_size == previous_size:
                    stable_count += 1
                else:
                    stable_count = 0

                if stable_count >= 3:
                    return True

                previous_size = current_size

            except OSError:
                stable_count = 0

            time.sleep(1)

        return False

    def get_file_size(self, file_path):

        try:
            file_size_bytes = Path(file_path).stat().st_size
            file_size_kb = file_size_bytes / 1024

            return f"{file_size_kb:.2f} KB"

        except OSError:
            return "Unavailable"


def start_monitoring(folder_path):

    folder = Path(folder_path)

    if not folder.exists():
        print("Folder does not exist!")
        return

    create_database()

    event_handler = FileMonitor()

    observer = Observer()

    observer.schedule(
        event_handler,
        str(folder),
        recursive=True
    )

    observer.start()

    print("\n======================================")
    print("       SMARTCLEAN AI FILE MONITOR")
    print("======================================")
    print("Monitoring folder:", folder)
    print("Press Ctrl+C to stop monitoring.")

    try:

        while True:
            time.sleep(1)

    except KeyboardInterrupt:

        print("\nStopping file monitor...")

        observer.stop()

    observer.join()

    print("File monitoring stopped.")


if __name__ == "__main__":

    downloads_folder = Path.home() / "Downloads"

    start_monitoring(downloads_folder)
