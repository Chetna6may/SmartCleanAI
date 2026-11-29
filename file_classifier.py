
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from image_engine.screenshot_detector import detect_screenshot


def classify_file(file_path):

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    # Image classification
    image_extensions = [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"
    ]

    if extension in image_extensions:

        result = detect_screenshot(file_path)

        if result in [
            "Screenshot",
            "Likely Screenshot",
            "Possible Screenshot"
        ]:
            return "Screenshots"

        return "Images"

    # Other file categories
    file_categories = {
        "Documents": [
            ".pdf", ".doc", ".docx", ".txt",
            ".ppt", ".pptx", ".xls", ".xlsx"
        ],
        "Videos": [
            ".mp4", ".mkv", ".avi", ".mov"
        ],
        "Audio": [
            ".mp3", ".wav", ".aac", ".flac"
        ],
        "Archives": [
            ".zip", ".rar", ".7z", ".tar"
        ],
        "Installers": [
            ".exe", ".msi"
        ],
        "Code Files": [
            ".py", ".cpp", ".java", ".js",
            ".html", ".css"
        ]
    }

    for category, extensions in file_categories.items():

        if extension in extensions:
            return category

    return "Other"


if __name__ == "__main__":

    test_files = [
        "test_files/Screenshot.png",
        "test_files/nature.jpg",
        "notes.pdf",
        "video.mp4",
        "project.py"
    ]

    print("\n========== SMARTCLEAN FILE CLASSIFIER ==========")

    for file in test_files:

        category = classify_file(file)

        print(Path(file).name, "->", category)
