# SmartClean AI — Intelligent Storage Management System

SmartClean AI helps users monitor files, identify duplicate images, review storage usage, and make safer cleanup decisions.

## Two separate modes

### 1. Local desktop mode
Runs on your own computer and retains the project's full local features:
- Watchdog monitoring of your Windows Downloads folder
- File classification and SQLite file history
- SHA-256 exact duplicate detection and pHash/histogram similar-image grouping
- Storage analytics and age/size-based review recommendations
- Keep Forever, Keep for 6 Months, Remind Later, and confirmed Delete decisions
- Desktop reminders through Plyer
- User-confirmed moves to the Windows Recycle Bin through Send2Trash

### 2. Hosted cloud demo
Deploy **streamlit_app.py** as the Streamlit entry point. It provides:
- A polished dashboard with illustrative sample data
- Category and storage charts
- File history and review suggestions
- An upload analyzer for files a visitor explicitly chooses
- Exact duplicate checking for uploaded files using SHA-256
- CSV export and image previews

**Cloud limitation:** A hosted app runs on a remote server. It cannot access a visitor's local Downloads folder, personal disk, desktop notifications, or Windows Recycle Bin. The cloud demo never deletes or modifies uploaded files. It uses sample data unless the visitor chooses uploads.

## Technology stack

Python, Streamlit, SQLite, Pandas, Pillow, ImageHash, Watchdog, SHA-256, Plyer, Send2Trash.

## Project structure

```text
SmartCleanAI/
├── agent/                    # Local agent package import paths
├── database/                 # SQLite package import path
├── image_engine/             # Image analysis package import paths
├── notifications/            # Desktop notification package import path
├── app.py                    # Local dashboard (local DB + Downloads)
├── streamlit_app.py          # Cloud-safe public demo
├── main.py                   # Local CLI menu
├── db.py                     # SQLite implementation
├── file_monitor.py           # Watchdog local monitor
├── decision_engine.py        # Local review and safe removal
├── duplicate_detector.py     # SHA-256 + pHash/histogram
├── duplicate_review.py       # Local duplicate review
├── file_classifier.py
├── cleanup_recommender.py
├── scheduler.py
├── storage_analytics.py
├── screenshot_detector.py
├── notifier.py
├── requirements.txt
└── README.md
```

The package files in `agent/`, `database/`, `image_engine/`, and `notifications/` expose the existing root modules through the import paths used by `main.py`.

## Run locally on Windows

Open PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

To launch the **local dashboard** in a second terminal:

```powershell
streamlit run app.py
```

The local dashboard reads the local SQLite database and can scan the current user's Downloads folder after the user starts a scan. Start the separate CLI monitor when you want continuous file monitoring.

## Deploy the hosted demo

In Streamlit Community Cloud, select this repository and set **Main file path** to:

```text
streamlit_app.py
```

Install dependencies from `requirements.txt`. Do not deploy `app.py` as the public demo entry point: that file is intentionally the local dashboard and uses the computer/server's local filesystem.

## Duplicate detection

- **Exact duplicates:** SHA-256 hashes are compared. Matching hashes mean identical file bytes.
- **Visually similar images:** the local image engine combines perceptual hashing with normalized histogram comparison to find likely similar images. Similarity is a review hint, not proof of identical content.
- Exact duplicate review recommends protecting one copy. Similar-looking images are left for manual inspection.

## Safe file management

The local decision engine supports Keep Forever, Keep for 6 Months, Remind Later (7, 15 or 30 days), and Delete after explicit confirmation. Send2Trash moves the selected file to the operating system's Recycle Bin/trash; it is not a permanent-delete operation. The database is updated after a successful move.

The hosted demo does not provide a delete action.

## Data and privacy

- The local SQLite database is created on the user's computer and should not be committed.
- Cloud sample records are illustrative, not personal device information.
- Upload analysis is limited to files deliberately selected in the browser upload control. Avoid uploading sensitive files to a public demo.
- No cloud feature grants access to a visitor's local folders or Recycle Bin.

## Author

**Chetna Vaswani**  
Computer Engineering Student
