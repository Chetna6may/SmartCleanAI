
from pathlib import Path
from PIL import Image

SCREENSHOT_KEYWORDS = [
    "screenshot",
    "screen shot",
    "snip",
    "capture",
    "screen_capture"
]

def detect_screenshot(image_path):

    image_path = Path(image_path)

    if not image_path.exists():
        return "File not found"

    try:
        # Check filename
        file_name = image_path.stem.lower()

        if any(keyword in file_name for keyword in SCREENSHOT_KEYWORDS):
            return "Screenshot"

        # Open image
        with Image.open(image_path) as image:

            width, height = image.size
            image_format = image.format

            # Read image metadata
            metadata = image.info

            # Check common screenshot dimensions
            common_screenshot_sizes = [
                (1920, 1080),
                (1366, 768),
                (1536, 864),
                (1440, 900),
                (1280, 720),
                (2560, 1440)
            ]

            if (width, height) in common_screenshot_sizes:
                return "Likely Screenshot"

            # Check screenshot-like aspect ratios
            aspect_ratio = width / height if height > 0 else 0

            if 1.6 <= aspect_ratio <= 1.8 and width >= 1200:
                return "Possible Screenshot"

            return "Ordinary Image"

    except Exception as error:
        return f"Error reading image: {error}"


if __name__ == "__main__":

    test_images = [
        "test_files/Screenshot.png",
        "test_files/nature.jpg"
    ]

    print("\n========== SCREENSHOT DETECTION ==========")

    for image_path in test_images:

        result = detect_screenshot(image_path)

        print("\nImage:", Path(image_path).name)
        print("Detection Result:", result)
