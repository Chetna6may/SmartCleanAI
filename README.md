

# SmartClean AI - Intelligent Storage Management System



SmartClean AI is a Python-based intelligent storage management system designed to help users monitor, organize, analyze, and manage files efficiently.



It combines automated file monitoring, intelligent file classification, image duplicate detection, storage analytics, and smart cleanup recommendations to make file management safer and easier.



## Key Features



- **Automated File Monitoring:** Monitors the Downloads folder and detects newly created or downloaded files.

- **File Classification:** Categorizes files into Images, Documents, Videos, Audio, Archives, Installers, Code Files, Screenshots, and Others.

- **Duplicate Image Detection:** Identifies exact duplicates using SHA-256 hashing and visually similar images using perceptual hashing and histogram comparison.

- **Safe Duplicate Review:** Recommends which exact duplicate to retain and requires user confirmation before moving files to the Recycle Bin.

- **Screenshot Detection:** Identifies potential screenshots using image dimensions, aspect ratios, and filename patterns.

- **Storage Analytics:** Displays file counts, category-wise storage information, and storage usage.

- **Smart Cleanup Recommendations:** Suggests files for review based on their age and size.

- **File Decision Engine:** Allows users to keep files, schedule reminders, or move selected files to the Recycle Bin.

- **Reminder System:** Provides desktop notifications for files requiring review.

- **Interactive Dashboard:** Provides a Streamlit dashboard for monitoring file information, reviewing duplicates, and managing cleanup.



## Technology Stack



| Technology | Purpose |

|---|---|

| Python | Core application logic |

| SQLite | File metadata and history |

| Streamlit | Interactive dashboard |

| Pandas | Data handling |

| Pillow | Image processing |

| ImageHash | Perceptual image hashing |

| Watchdog | Real-time file monitoring |

| SHA-256 | Exact duplicate detection |

| Plyer | Desktop notifications |

| Send2Trash | Safe file removal |



## Project Structure



```text

SmartCleanAI/

|

|-- agent/

|   |-- cleanup_recommender.py

|   |-- decision_engine.py

|   |-- duplicate_review.py

|   |-- file_classifier.py

|   |-- file_monitor.py

|   |-- scheduler.py

|   |-- storage_analytics.py

|

|-- dashboard/

|   |-- app.py

|

|-- database/

|   |-- db.py

|

|-- image_engine/

|   |-- duplicate_detector.py

|   |-- screenshot_detector.py

|

|-- notifications/

|   |-- notifier.py

|

|-- test_files/

|

|-- main.py

|-- requirements.txt

|-- .gitignore

|-- README.md

```



## Installation and Setup



### 1. Clone the repository



```bash

git clone <YOUR_GITHUB_REPOSITORY_URL>

cd SmartCleanAI

```



Replace the placeholder with your actual GitHub repository URL.



### 2. Create a virtual environment



```bash

python -m venv venv

```



### 3. Activate the virtual environment



For Windows PowerShell:



```powershell

.\venv\Scripts\Activate.ps1

```



### 4. Install dependencies



```bash

pip install -r requirements.txt

```



The SQLite database and required table are initialized automatically when the application starts.



## Running the Application



### Command-Line Application



```bash

python main.py

```



The application provides the following menu options:



1. Start File Monitoring

2. Review Duplicate Images

3. View Storage Analytics

4. View Cleanup Recommendations

5. Review a File using the Decision Engine

6. Check File Reminders

7. Detect Screenshots

8. Exit



### Streamlit Dashboard



Open another terminal, activate the virtual environment, and run:



```bash

streamlit run dashboard/app.py

```



The interactive dashboard will open in your browser.



## Duplicate Detection Approach



SmartClean AI uses two approaches to identify duplicate images.



### 1. Exact Duplicate Detection



SHA-256 hashing generates a content hash for each image. Images with matching hashes are identified as exact duplicates.



### 2. Visually Similar Image Detection



Perceptual hashing and image histogram comparison help identify visually similar images, including resized or slightly modified copies.



The system recommends retaining one copy for exact duplicates. Visually similar images are presented for manual review rather than automatic removal.



## Safe File Management



File safety is a key design principle of SmartClean AI.



- No automatic file deletion.

- User confirmation is required before removing selected files.

- Selected files are moved to the system Recycle Bin using Send2Trash.

- Database records are updated after successful file removal.

- Cleanup recommendations do not independently remove files.

- The recommended copy in an exact duplicate group is protected from removal through the review workflow.



## Future Enhancements



- AI-powered file organization and categorization.

- Advanced duplicate detection for documents and videos.

- Cloud storage integration.

- Improved cleanup recommendations based on user behavior.

- Advanced storage optimization and reporting.

- More detailed file analysis and visualization.



## Author



**Chetna Vaswani**



Computer Engineering Student



---



SmartClean AI - Making file management smarter, safer, and more efficient.





