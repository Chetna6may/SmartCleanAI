
from PIL import Image
from pathlib import Path
from datetime import datetime
from send2trash import send2trash

from image_engine.duplicate_detector import find_duplicate_images


def get_file_details(file_path):

    file_size = file_path.stat().st_size

    modified_time = datetime.fromtimestamp(
        file_path.stat().st_mtime
    )

    with Image.open(file_path) as image:

        width, height = image.size
        image_format = image.format

    return file_size, modified_time, width, height, image_format


def review_duplicates(folder_path):

    print("\n========== SMARTCLEAN DUPLICATE REVIEW ==========")

    duplicate_groups, image_data = find_duplicate_images(folder_path)

    if not duplicate_groups:
        print("\nNo duplicate images found.")
        return

    for group_number, group in enumerate(duplicate_groups, start=1):

        first_hash = image_data[group[0]]["sha256"]

        all_exact = all(
            image_data[path]["sha256"] == first_hash
            for path in group
        )

        print(f"\n========== GROUP {group_number} ==========")

        if all_exact:
            print("Type: Exact Duplicates")
        else:
            print("Type: Visually Similar Images")

        print("\nFiles found:")

        for index, image_path in enumerate(group, start=1):

            size, modified_time, width, height, image_format = (
                get_file_details(image_path)
            )

            print(f"\n{index}. {image_path.name}")
            print(f"   Full Path: {image_path}")
            print(f"   Size: {size / 1024:.2f} KB")
            print(f"   Dimensions: {width} x {height}")
            print(f"   Format: {image_format}")
            print(f"   Modified: {modified_time}")

        recommended_file = None

        if all_exact:

            recommended_file = max(
                group,
                key=lambda path: (
                    image_data[path]["size"],
                    path.stat().st_mtime
                )
            )

            print("\nRecommended file to keep:")
            print(recommended_file)

            print("Reason: Exact duplicate. "
                  "Keeping the larger or newer copy.")

        else:

            print("\nNo automatic keep recommendation.")
            print("These images are visually similar, "
                  "but may contain different content.")

        print("\nNo files will be removed without confirmation.")

        choice = input(
            "\nDo you want to review files for removal? (yes/no): "
        ).strip().lower()

        if choice != "yes":
            print("Group skipped.")
            continue

        for image_path in group:

            if all_exact and image_path == recommended_file:
                print("\nKeeping recommended file:", image_path)
                continue

            if all_exact:
                print("\nThis file is an exact duplicate.")
            else:
                print("\nThis file is visually similar, "
                      "not an exact duplicate.")

            confirmation = input(
                f"Move {image_path} to Recycle Bin? (yes/no): "
            ).strip().lower()

            if confirmation == "yes":

                try:
                    send2trash(str(image_path))
                    print("Moved to Recycle Bin:", image_path)

                except Exception as error:
                    print("Could not move file:", error)

            else:
                print("File kept:", image_path.name)

    print("\n========== REVIEW COMPLETED ==========")


if __name__ == "__main__":

    downloads_folder = Path.home() / "Downloads"

    review_duplicates(downloads_folder)
