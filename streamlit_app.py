from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import datetime
from io import BytesIO

import pandas as pd
import streamlit as st
from PIL import Image, UnidentifiedImageError

st.set_page_config(page_title="SmartClean AI | Cloud Demo", page_icon="🧹", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1250px;}
.hero {padding: 1.5rem 1.7rem; border-radius: 18px; background: linear-gradient(120deg,#102a43,#176b87); color: white; margin-bottom: 1.2rem;}
.hero h1 {color:white; margin:0; font-size:2.1rem;}
.hero p {color:#e5f4fa; margin:.45rem 0 0 0;}
.small-note {font-size:.88rem; opacity:.82;}
</style>
""", unsafe_allow_html=True)

SAMPLE_ROWS = [
    {"File name":"Semester_Notes.pdf","Category":"Documents","Size (MB)":4.8,"Age (days)":132,"Status":"Review suggested"},
    {"File name":"Project_Demo.mp4","Category":"Videos","Size (MB)":86.2,"Age (days)":24,"Status":"Keep"},
    {"File name":"Vacation_01.jpg","Category":"Images","Size (MB)":3.1,"Age (days)":205,"Status":"Review suggested"},
    {"File name":"Python_Assignment.py","Category":"Code Files","Size (MB)":0.04,"Age (days)":12,"Status":"Keep"},
    {"File name":"Presentation_Final.pptx","Category":"Documents","Size (MB)":12.6,"Age (days)":91,"Status":"Review suggested"},
    {"File name":"Screen_Capture.png","Category":"Screenshots","Size (MB)":1.7,"Age (days)":47,"Status":"Review suggested"},
    {"File name":"Music_Collection.zip","Category":"Archives","Size (MB)":420.0,"Age (days)":310,"Status":"Priority review"},
    {"File name":"Lecture_Audio.mp3","Category":"Audio","Size (MB)":28.4,"Age (days)":5,"Status":"Keep"},
]

def classify(name: str) -> str:
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    groups = {
        "Images": {"jpg","jpeg","png","gif","bmp","webp"},
        "Documents": {"pdf","doc","docx","txt","ppt","pptx","xls","xlsx"},
        "Videos": {"mp4","mkv","avi","mov","webm"},
        "Audio": {"mp3","wav","aac","flac","m4a"},
        "Archives": {"zip","rar","7z","tar","gz"},
        "Installers": {"exe","msi","dmg","deb"},
        "Code Files": {"py","cpp","java","js","html","css","json","sql"},
    }
    for category, extensions in groups.items():
        if ext in extensions:
            return category
    return "Other"

def inspect_upload(upload):
    payload = upload.getvalue()
    digest = hashlib.sha256(payload).hexdigest()
    category = classify(upload.name)
    size_mb = len(payload) / (1024 * 1024)
    dimensions = ""
    if category == "Images":
        try:
            with Image.open(BytesIO(payload)) as im:
                dimensions = f"{im.width} × {im.height}"
        except (UnidentifiedImageError, OSError):
            dimensions = "Unreadable image"
    return {"File name": upload.name, "Category": category,
            "Size (MB)": round(size_mb, 3), "SHA-256": digest,
            "Dimensions": dimensions, "Bytes": len(payload)}

st.markdown('<div class="hero"><h1>🧹 SmartClean AI</h1><p>Intelligent storage insights · duplicate review · safer cleanup decisions</p><p class="small-note">Interactive cloud demo — sample data and files you choose to upload</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.title("SmartClean AI")
    page = st.radio("Workspace", ["Overview", "Explore sample files", "Analyze my uploads", "How it works"])
    st.divider()
    st.caption("Cloud-safe demonstration")
    st.info("This hosted demo cannot access your computer's Downloads folder, desktop notifications, or Recycle Bin.")

if page == "Overview":
    st.subheader("Your storage, at a glance")
    st.write("Explore a realistic sample dashboard, then try the upload analyzer with files you explicitly select.")
    total = sum(r["Size (MB)"] for r in SAMPLE_ROWS)
    review_count = sum(r["Status"] != "Keep" for r in SAMPLE_ROWS)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Sample files", len(SAMPLE_ROWS))
    c2.metric("Sample storage", f"{total:.1f} MB")
    c3.metric("Needs review", review_count)
    c4.metric("Categories", len(set(r["Category"] for r in SAMPLE_ROWS)))
    df = pd.DataFrame(SAMPLE_ROWS)
    left,right = st.columns([1.1,1])
    with left:
        st.markdown("#### Storage by category")
        by_cat = df.groupby("Category", as_index=False)["Size (MB)"].sum().sort_values("Size (MB)", ascending=False)
        st.bar_chart(by_cat, x="Category", y="Size (MB)")
    with right:
        st.markdown("#### Review recommendations")
        st.dataframe(df[["File name","Age (days)","Status"]].sort_values("Age (days)", ascending=False), hide_index=True, use_container_width=True)
    st.caption("All numbers on this page are illustrative sample data, not information from your device.")

elif page == "Explore sample files":
    st.subheader("Sample file history")
    st.write("Filter and inspect the demonstration dataset.")
    df = pd.DataFrame(SAMPLE_ROWS)
    cats = ["All"] + sorted(df["Category"].unique().tolist())
    chosen = st.selectbox("Category", cats)
    if chosen != "All":
        df = df[df["Category"] == chosen]
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.markdown("#### Cleanup review policy")
    st.write("Recommendations are prompts to review old or large files. They do not delete anything.")
    st.warning("Sample records are fictional and reset when the app session restarts.")

elif page == "Analyze my uploads":
    st.subheader("Analyze files you choose")
    st.write("Select files below to inspect their names, types, sizes and exact byte-for-byte duplicates.")
    uploads = st.file_uploader("Choose files", accept_multiple_files=True, help="Files are processed in this Streamlit session only. No local folder scan or deletion is performed.")
    if uploads:
        rows = [inspect_upload(item) for item in uploads]
        uploaded_df = pd.DataFrame(rows)
        total_mb = uploaded_df["Size (MB)"].sum()
        groups = defaultdict(list)
        for row in rows:
            groups[row["SHA-256"]].append(row["File name"])
        exact_groups = {key: names for key,names in groups.items() if len(names) > 1}
        c1,c2,c3 = st.columns(3)
        c1.metric("Files analyzed", len(rows))
        c2.metric("Total upload size", f"{total_mb:.2f} MB")
        c3.metric("Exact duplicate groups", len(exact_groups))
        st.dataframe(uploaded_df[["File name","Category","Size (MB)","Dimensions"]], hide_index=True, use_container_width=True)
        if exact_groups:
            st.markdown("#### Exact duplicate candidates")
            for names in exact_groups.values():
                st.warning("Same file content: " + " · ".join(names))
        else:
            st.success("No byte-for-byte duplicates found among these uploads.")
        images = [item for item in uploads if classify(item.name) == "Images"]
        if images:
            st.markdown("#### Image preview")
            cols = st.columns(min(3, len(images)))
            for i,item in enumerate(images):
                try:
                    with Image.open(BytesIO(item.getvalue())) as im:
                        cols[i % len(cols)].image(im.copy(), caption=item.name, use_container_width=True)
                except (UnidentifiedImageError, OSError):
                    pass
        st.download_button("Download analysis as CSV", uploaded_df.drop(columns=["SHA-256","Bytes"]).to_csv(index=False).encode("utf-8"), "smartclean_upload_report.csv", "text/csv")
        st.caption("The analyzer checks exact duplicates using SHA-256. It does not remove, move, or modify uploaded files.")
    else:
        st.info("Choose one or more files to start. Or explore the sample dashboard without uploading anything.")

elif page == "How it works":
    st.subheader("Two ways to use SmartClean AI")
    a,b = st.columns(2)
    with a:
        st.markdown("### 🖥️ Local desktop mode")
        st.write("Run the project on your own Windows computer for Downloads monitoring, SQLite history, duplicate-image scanning, review reminders, and user-confirmed moves to the Recycle Bin.")
        st.code("python main.py\nstreamlit run app.py", language="powershell")
        st.success("Local mode can access only the folders and files available to the user running it.")
    with b:
        st.markdown("### ☁️ Hosted demo mode")
        st.write("The deployed Streamlit app uses fictional sample records and files that a visitor deliberately uploads. It runs in an isolated cloud environment.")
        st.code("streamlit run streamlit_app.py", language="powershell")
        st.info("Cloud mode cannot scan a visitor's PC, send their desktop notifications, or move their files to their Windows Recycle Bin.")
    st.markdown("### Safety principles")
    st.markdown("- No automatic deletion.\n- Similar-looking images should be reviewed by a person.\n- SHA-256 identifies byte-identical files.\n- Cleanup suggestions are recommendations, not commands.\n- Local and cloud capabilities are described separately.")

st.divider()
st.caption("SmartClean AI · A safe storage-management project by Chetna Vaswani")
