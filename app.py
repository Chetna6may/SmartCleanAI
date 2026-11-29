
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd

from send2trash import send2trash

from database.db import (
    create_database,
    get_all_files,
    mark_file_deleted
)
from image_engine.duplicate_detector import (
    find_duplicate_images,
    calculate_storage_savings
)

from agent.duplicate_review import get_file_details


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SmartClean AI",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="expanded"
)
create_database()


# =====================================================
# SESSION STATE
# =====================================================

if "duplicate_scan" not in st.session_state:
    st.session_state.duplicate_scan = None

if "scan_version" not in st.session_state:
    st.session_state.scan_version = 0

if "last_action_message" not in st.session_state:
    st.session_state.last_action_message = ""

if "last_action_errors" not in st.session_state:
    st.session_state.last_action_errors = []


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.title("🧹 SmartClean AI")

    st.caption("Intelligent Storage Management")

    st.divider()

    st.subheader("Navigation")

    st.write("📊 Dashboard Overview")
    st.write("📁 File History")
    st.write("🔍 Duplicate Detection")
    st.write("🛡️ Safe File Cleanup")

    st.divider()

    if st.button("🔄 Refresh Dashboard", width="stretch"):
        st.rerun()

    st.caption("Smart storage management with safe cleanup.")


# =====================================================
# DISPLAY ACTION MESSAGES
# =====================================================

if st.session_state.last_action_message:

    st.success(st.session_state.last_action_message)

    st.session_state.last_action_message = ""


if st.session_state.last_action_errors:

    for error in st.session_state.last_action_errors:
        st.error(error)

    st.session_state.last_action_errors = []


# =====================================================
# HEADER
# =====================================================

st.title("🧹 SmartClean AI")

st.subheader("Intelligent Storage Management System")

st.write(
    "Monitor files, identify duplicate images, "
    "analyze storage usage and manage cleanup recommendations "
    "through a safe and intelligent dashboard."
)

st.divider()


# =====================================================
# DATABASE DASHBOARD
# =====================================================

all_files = get_all_files()

active_files = [
    file for file in all_files
    if file[8] != "deleted"
]

total_files = len(active_files)

total_storage = sum(
    file[4] or 0 for file in active_files
)

storage_mb = total_storage / (1024 * 1024)

st.header("📊 Dashboard Overview")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total Active Files",
        total_files
    )

with col2:

    st.metric(
        "Storage Used",
        f"{storage_mb:.2f} MB"
    )

with col3:

    if st.session_state.duplicate_scan:

        group_count = len(
            st.session_state.duplicate_scan["groups"]
        )

        st.metric(
            "Duplicate Groups",
            group_count
        )

    else:

        st.metric(
            "Duplicate Groups",
            "Not scanned"
        )


st.divider()


# =====================================================
# CATEGORY-WISE FILE SUMMARY
# =====================================================

st.header("📂 Category-wise File Summary")

category_counts = {}

for file in active_files:

    category = file[5] or "Other"

    category_counts[category] = (
        category_counts.get(category, 0) + 1
    )


if category_counts:

    category_df = pd.DataFrame(
        list(category_counts.items()),
        columns=["Category", "File Count"]
    )

    st.bar_chart(
        category_df,
        x="Category",
        y="File Count",
        width="stretch"
    )

else:

    st.info("No active files found.")


st.divider()


# =====================================================
# FILE HISTORY
# =====================================================

st.header("📋 File History")

if active_files:

    file_data = []

    for file in active_files:

        file_data.append({

            "ID": file[0],

            "File Name": file[1],

            "Extension": file[3],

            "Size (KB)": round(
                (file[4] or 0) / 1024,
                2
            ),

            "Category": file[5],

            "Status": file[8]

        })

    file_df = pd.DataFrame(file_data)

    st.dataframe(
        file_df,
        width="stretch",
        hide_index=True
    )

else:

    st.info("No active file records available.")


st.divider()


# =====================================================
# DUPLICATE IMAGE DETECTION
# =====================================================

st.header("🔍 Duplicate Image Detection")

st.write(
    "Scan your Downloads folder to identify exact duplicate "
    "images and visually similar images."
)

downloads_folder = Path.home() / "Downloads"

st.write("**Folder being scanned:**", str(downloads_folder))


# =====================================================
# SCAN BUTTON
# =====================================================

if st.button(
    "🔎 Scan for Duplicate Images",
    type="primary",
    width="stretch"
):

    if not downloads_folder.exists():

        st.error("Downloads folder not found.")

    else:

        try:

            with st.spinner(
                "Scanning images. Please wait..."
            ):

                duplicate_groups, image_data = (
                    find_duplicate_images(downloads_folder)
                )

                exact_groups, similar_groups, savings = (
                    calculate_storage_savings(
                        duplicate_groups,
                        image_data
                    )
                )

            st.session_state.duplicate_scan = {

                "groups": duplicate_groups,

                "image_data": image_data

            }

            st.session_state.scan_version += 1

            st.success("Image scanning completed!")

        except Exception as error:

            st.error(
                f"An error occurred during image scanning: {error}"
            )


# =====================================================
# DISPLAY SCAN RESULTS
# =====================================================

scan = st.session_state.duplicate_scan

if scan is not None:

    duplicate_groups = scan["groups"]

    image_data = scan["image_data"]

    exact_groups, similar_groups, savings = (
        calculate_storage_savings(
            duplicate_groups,
            image_data
        )
    )


    # -------------------------------------------------
    # DUPLICATE SUMMARY
    # -------------------------------------------------

    st.subheader("Duplicate Detection Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Images Scanned",
            len(image_data)
        )

    with col2:

        st.metric(
            "Exact Duplicate Groups",
            exact_groups
        )

    with col3:

        st.metric(
            "Similar Image Groups",
            similar_groups
        )

    with col4:

        st.metric(
            "Potential Savings",
            f"{savings / (1024 * 1024):.2f} MB"
        )


    st.divider()


    # -------------------------------------------------
    # DUPLICATE GROUPS
    # -------------------------------------------------

    if duplicate_groups:

        st.subheader("Duplicate Image Groups")

        selected_files = []

        for number, group in enumerate(
            duplicate_groups,
            start=1
        ):

            # Keep only files that still exist
            existing_group = [
                path for path in group
                if path.exists()
            ]

            if len(existing_group) < 2:
                continue

            group = existing_group

            # Identify exact duplicate groups
            first_hash = image_data[group[0]]["sha256"]

            all_exact = all(
                image_data[path]["sha256"] == first_hash
                for path in group
            )

            if all_exact:

                group_type = "Exact Duplicates"

            else:

                group_type = "Visually Similar Images"


            # -------------------------------------------------
            # RECOMMEND A FILE TO KEEP
            # -------------------------------------------------

            recommended_file = None

            if all_exact:

                recommended_file = max(
                    group,
                    key=lambda path: (
                        image_data[path]["size"],
                        path.stat().st_mtime
                    )
                )


            with st.expander(
                f"Group {number} - {group_type}",
                expanded=False
            ):

                if all_exact:

                    st.success(
                        "Recommended file to keep: "
                        + recommended_file.name
                    )

                    st.caption(
                        "Reason: These files have identical content. "
                        "The larger or newer copy is recommended."
                    )

                else:

                    st.warning(
                        "These images may contain different content. "
                        "No automatic keep recommendation is provided."
                    )


                # -------------------------------------------------
                # DISPLAY FILE DETAILS
                # -------------------------------------------------

                for index, path in enumerate(group):

                    st.write("**File:**", path.name)

                    st.caption(str(path))

                    details = image_data[path]

                    st.write(
                        "**Size:**",
                        f"{details['size'] / 1024:.2f} KB"
                    )

                    try:

                        (
                            file_size,
                            modified_time,
                            width,
                            height,
                            image_format
                        ) = get_file_details(path)

                        st.write(
                            "**Dimensions:**",
                            f"{width} x {height}"
                        )

                        st.write(
                            "**Format:**",
                            image_format
                        )

                        st.write(
                            "**Modified:**",
                            modified_time.strftime(
                                "%d-%m-%Y %H:%M:%S"
                            )
                        )

                    except Exception as error:

                        st.warning(
                            f"Could not read file details: {error}"
                        )


                    # -------------------------------------------------
                    # PROTECT RECOMMENDED EXACT COPY
                    # -------------------------------------------------

                    if all_exact and path == recommended_file:

                        st.info(
                            "🛡️ This file is protected as the "
                            "recommended copy to keep."
                        )

                    else:

                        checkbox_key = (
                            f"remove_{st.session_state.scan_version}_"
                            f"{number}_{index}"
                        )

                        if st.checkbox(
                            "Select this file for Recycle Bin review",
                            key=checkbox_key
                        ):

                            selected_files.append(path)


                    st.divider()


        st.divider()


        # =====================================================
        # SAFE FILE REMOVAL
        # =====================================================

        st.subheader("🗑️ Review Selected Files")

        st.write(
            f"Selected files for removal: {len(selected_files)}"
        )


        if selected_files:

            st.write("**Files selected:**")

            for path in selected_files:

                st.write("- ", path.name)


            confirm_removal = st.checkbox(
                "I have reviewed these files and confirm "
                "that I want to move the selected files "
                "to the Windows Recycle Bin.",
                key=f"confirm_{st.session_state.scan_version}"
            )


            if st.button(
                "Move Confirmed Files to Recycle Bin",
                type="primary",
                width="stretch"
            ):

                if not confirm_removal:

                    st.error(
                        "Please confirm the removal before continuing."
                    )

                else:

                    moved_files = []

                    failed_files = []

                    database_warnings = []


                    # -------------------------------------------------
                    # MOVE SELECTED FILES
                    # -------------------------------------------------

                    for path in selected_files:

                        try:

                            if not path.exists():

                                failed_files.append(
                                    (
                                        path.name,
                                        "File no longer exists."
                                    )
                                )

                                continue


                            # Move file to Windows Recycle Bin
                            send2trash(str(path))

                            moved_files.append(path)


                            # -------------------------------------------------
                            # UPDATE DATABASE AFTER SUCCESSFUL MOVE
                            # -------------------------------------------------

                            try:

                                updated = mark_file_deleted(path)

                                if not updated:

                                    database_warnings.append(
                                        f"{path.name}: File moved, "
                                        "but no matching database record "
                                        "was found."
                                    )

                            except Exception as database_error:

                                database_warnings.append(
                                    f"{path.name}: File moved, "
                                    f"but database update failed: "
                                    f"{database_error}"
                                )


                        except Exception as error:

                            failed_files.append(
                                (
                                    path.name,
                                    str(error)
                                )
                            )


                    # -------------------------------------------------
                    # UPDATE OLD DUPLICATE SCAN RESULTS
                    # -------------------------------------------------

                    if moved_files:

                        moved_set = set(moved_files)

                        updated_groups = []

                        for group in duplicate_groups:

                            remaining = [
                                path for path in group
                                if path not in moved_set
                                and path.exists()
                            ]

                            if len(remaining) > 1:

                                updated_groups.append(remaining)


                        for path in moved_files:

                            image_data.pop(path, None)


                        st.session_state.duplicate_scan = {

                            "groups": updated_groups,

                            "image_data": image_data

                        }

                        st.session_state.scan_version += 1


                    # -------------------------------------------------
                    # ACTION RESULTS
                    # -------------------------------------------------

                    if moved_files:

                        st.session_state.last_action_message = (
                            f"{len(moved_files)} file(s) successfully "
                            "moved to the Windows Recycle Bin."
                        )


                    if failed_files:

                        for file_name, reason in failed_files:

                            st.session_state.last_action_errors.append(
                                f"{file_name}: {reason}"
                            )


                    if database_warnings:

                        for warning in database_warnings:

                            st.session_state.last_action_errors.append(
                                warning
                            )


                    if not moved_files and not failed_files:

                        st.session_state.last_action_errors.append(
                            "No files were moved."
                        )


                    # Refresh database metrics and scan display
                    st.rerun()


        else:

            st.info(
                "Select files above if you want to review "
                "them for removal."
            )


    else:

        st.success("No duplicate image groups found.")


    # -------------------------------------------------
    # SAFETY NOTICE
    # -------------------------------------------------

    st.warning(
        "Files are never removed automatically. "
        "Only individually selected and confirmed files "
        "can be moved to the Windows Recycle Bin."
    )


else:

    st.info(
        "Click 'Scan for Duplicate Images' to begin."
    )


st.divider()


# =====================================================
# PROJECT FEATURES
# =====================================================

st.header("🧠 SmartClean AI Features")

st.markdown("""
- 📁 Intelligent File Monitoring
- 🔍 Exact and Visually Similar Image Detection
- 📊 Storage Analytics
- 🧠 Smart Cleanup Recommendations
- 🔔 File Review Reminders
- 🖼️ Screenshot Detection
- 🛡️ Safe Recycle Bin Management
- 📋 SQLite File History
""")

st.divider()

st.success(
    "SmartClean AI Dashboard is connected to the SQLite database."
)

st.caption(
    "SmartClean AI | Intelligent Storage Management System"
)
