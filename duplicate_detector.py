
from pathlib import Path
from PIL import Image
import imagehash
import hashlib


def calculate_sha256(file_path):

    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as file:

            for chunk in iter(lambda: file.read(4096), b""):
                sha256.update(chunk)

        return sha256.hexdigest()

    except OSError as error:
        print("Could not calculate SHA-256:", file_path.name)
        print("Error:", error)
        return None


def calculate_image_data(image_path):

    try:
        with Image.open(image_path) as image:

            image = image.convert("RGB")

            image_hash = imagehash.phash(image)

            image = image.resize((256, 256))
            histogram = image.histogram()

            total_pixels = sum(histogram)

            normalized_histogram = [
                value / total_pixels for value in histogram
            ]

        return image_hash, normalized_histogram

    except Exception as error:
        print("Could not process:", image_path.name)
        print("Error:", error)
        return None, None


def compare_histograms(histogram1, histogram2):

    difference = 0

    for value1, value2 in zip(histogram1, histogram2):
        difference += abs(value1 - value2)

    return difference


def find_duplicate_images(folder_path):

    folder_path = Path(folder_path)

    image_extensions = [
        ".jpg", ".jpeg", ".png",
        ".bmp", ".webp", ".gif"
    ]

    image_data = {}

    ignored_folders = {
        "venv",
        ".venv",
        "__pycache__",
        "site-packages",
        "node_modules",
        ".git",
        "build",
        "dist"
    }

    for image_path in folder_path.rglob("*"):

        folder_parts = [
            part.lower() for part in image_path.parts
        ]

        if any(
            part in ignored_folders or part.startswith("winlibs")
            for part in folder_parts
        ):
            continue

        if not image_path.is_file():
            continue

        if image_path.suffix.lower() not in image_extensions:
            continue

        image_hash, histogram = calculate_image_data(image_path)

        if image_hash is None:
            continue

        sha256_hash = calculate_sha256(image_path)

        if sha256_hash is None:
            continue

        image_data[image_path] = {
            "hash": image_hash,
            "histogram": histogram,
            "sha256": sha256_hash,
            "size": image_path.stat().st_size
        }

    duplicate_groups = []
    processed_images = set()

    image_paths = list(image_data.keys())

    for i in range(len(image_paths)):

        first_image = image_paths[i]

        if first_image in processed_images:
            continue

        similar_group = [first_image]

        for j in range(i + 1, len(image_paths)):

            second_image = image_paths[j]

            if second_image in processed_images:
                continue

            first_data = image_data[first_image]
            second_data = image_data[second_image]

            # Exact duplicate check
            if first_data["sha256"] == second_data["sha256"]:

                similar_group.append(second_image)
                processed_images.add(second_image)
                continue

            # Visual similarity check
            hash_difference = (
                first_data["hash"] - second_data["hash"]
            )

            histogram_difference = compare_histograms(
                first_data["histogram"],
                second_data["histogram"]
            )

            if hash_difference <= 5 and histogram_difference <= 0.15:

                similar_group.append(second_image)
                processed_images.add(second_image)

        if len(similar_group) > 1:
            duplicate_groups.append(similar_group)

        processed_images.add(first_image)

    return duplicate_groups, image_data


def calculate_storage_savings(duplicate_groups, image_data):

    exact_groups = 0
    similar_groups = 0
    potential_savings = 0

    for group in duplicate_groups:

        first_hash = image_data[group[0]]["sha256"]

        all_exact = all(
            image_data[path]["sha256"] == first_hash
            for path in group
        )

        if all_exact:

            exact_groups += 1

            group_sizes = [
                image_data[path]["size"] for path in group
            ]

            potential_savings += sum(group_sizes) - max(group_sizes)

        else:
            similar_groups += 1

    return exact_groups, similar_groups, potential_savings


if __name__ == "__main__":

    scan_folder = Path.home() / "Downloads"

    print("\n========== SMARTCLEAN STORAGE ANALYSIS ==========")
    print("Scanning:", scan_folder)

    duplicate_groups, image_data = find_duplicate_images(scan_folder)

    exact_groups, similar_groups, potential_savings = (
        calculate_storage_savings(duplicate_groups, image_data)
    )

    print("\n========== DUPLICATE REPORT ==========")

    for group_number, group in enumerate(duplicate_groups, start=1):

        first_hash = image_data[group[0]]["sha256"]

        all_exact = all(
            image_data[path]["sha256"] == first_hash
            for path in group
        )

        print("\nGroup:", group_number)

        for image_path in group:
            print("Path:", image_path)

        if all_exact:
            print("Type: Exact Duplicates")
        else:
            print("Type: Visually Similar Images")

    print("\n========== STORAGE SUMMARY ==========")

    print("Total image groups:", len(duplicate_groups))
    print("Exact duplicate groups:", exact_groups)
    print("Similar image groups:", similar_groups)

    print(
        "Potential storage savings:",
        f"{potential_savings / (1024 * 1024):.2f} MB"
    )

    print("\nNo files were deleted or modified.")
    print("Detection completed.")
