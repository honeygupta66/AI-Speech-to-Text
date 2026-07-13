import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
import google.generativeai as genai
import time
from io import BytesIO
from docx import Document
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from streamlit_extras.stylable_container import stylable_container
import pyperclip

# ======================================================
# Load Environment Variables
# ======================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY not found in .env")
    st.stop()

if not GEMINI_API_KEY:
    st.error("❌ GEMINI_API_KEY not found in .env")
    st.stop()


# ======================================================
# ======================================================
# DOCX Function
# ======================================================

def create_docx(text):
    doc = Document()
    doc.add_heading("AI Speech-to-Text Transcript", level=1)
    doc.add_paragraph(text)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return buffer


# ======================================================
# PDF Function
# ======================================================

def create_pdf(text):
    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = [
        Paragraph("<b>AI Speech-to-Text Transcript</b>", styles["Heading1"]),
        Paragraph(text.replace("\n", "<br/>"), styles["BodyText"])
    ]

    doc.build(story)

    buffer.seek(0)

    return buffer

# ======================================================
# Configure APIs
# ======================================================

groq_client = Groq(api_key=GROQ_API_KEY)

genai.configure(api_key=GEMINI_API_KEY)
gemini = genai.GenerativeModel("gemini-2.5-flash")

# ======================================================
# Streamlit Page
# ======================================================

st.set_page_config(
    page_title="AI Speech-to-Text",
    page_icon="🎤",
    layout="wide"
)
# ======================================================
# Sidebar
# ======================================================
with st.sidebar:

    st.title("🎤 Speech AI")

    st.markdown("---")

    st.success("Version 1.0")

    st.markdown("### 🚀 Powered By")

    st.write("⚡ Groq Whisper")
    st.write("🤖 Gemini 2.5 Flash")

    st.markdown("---")

    st.info("Made with ❤️ by Honey Gupta")
st.markdown("""
<style>

/* Background */

.stApp{
background:
linear-gradient(135deg,#EEF2FF,#FFFFFF);
}

/* Main Container */

.block-container{
padding-top:2rem;
padding-bottom:2rem;
}

/* Buttons */

.stButton>button{

background:linear-gradient(90deg,#4F46E5,#2563EB);

color:white;

font-size:18px;

font-weight:600;

height:55px;

border:none;

border-radius:14px;

box-shadow:0 10px 20px rgba(0,0,0,.15);

transition:.3s;

width:100%;
}

.stButton>button:hover{

transform:scale(1.03);

background:linear-gradient(90deg,#3730A3,#1D4ED8);

}

/* Text Areas */

textarea{

border-radius:16px !important;

background:#FFFFFF !important;

box-shadow:0 8px 18px rgba(0,0,0,.08);

}

/* Metrics */

[data-testid="stMetric"]{

background:white;

padding:15px;

border-radius:15px;

box-shadow:0 10px 20px rgba(0,0,0,.08);

}

/* Sidebar */

section[data-testid="stSidebar"]{

background:#1E293B;

}

section[data-testid="stSidebar"] *{

color:white;

}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="
padding:35px;
border-radius:20px;
background:linear-gradient(135deg,#4F46E5,#2563EB);
text-align:center;
color:white;
box-shadow:0 10px 25px rgba(0,0,0,.2);
">

<h1 style="font-size:52px;">
🎤 Speech AI
</h1>

<h4>
Fast • Accurate • AI Powered Speech Transcription
</h4>

<p style="font-size:18px;">
⚡ Powered by Groq Whisper &nbsp;&nbsp;&nbsp;
🤖 Enhanced with Gemini AI
</p>

</div>
""", unsafe_allow_html=True)

st.write("")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("⚡ Speed", "Fast")

with col2:
    st.metric("🎯 Accuracy", "99%")

with col3:
    st.metric("🤖 AI Model", "Groq + Gemini")

# ======================================================
# Upload Audio
# ======================================================
# ======================================================
# Language Selection
# ======================================================

language = st.selectbox(
    "🌍 Select Language",
    [
        "auto",
        "en",
        "hi",
        "fr",
        "de",
        "es",
        "ja",
        "ko"
    ]
)
with st.container(border=True):

    st.subheader("📂 Upload Audio")
    st.markdown("""
<div style="
background:white;
padding:25px;
border-radius:20px;
box-shadow:0 8px 20px rgba(0,0,0,0.12);
margin-bottom:20px;
">

<h3 style="color:#4F46E5;">📂 Upload Your Audio</h3>

<p style="color:gray;">
Supported Formats:
<b>MP3 • WAV • M4A • OGG • FLAC</b>
</p>

</div>
""", unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "",
    type=["mp3","wav","m4a","mpeg","ogg","flac"]
)

if uploaded_file is not None:

    st.audio(uploaded_file)

    st.success(f"Uploaded: {uploaded_file.name}")

    st.markdown("""
<h2 style="color:#4F46E5;">
📁 File Details
</h2>
""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "📄 File Name",
            uploaded_file.name
        )

    with col2:
        st.metric(
            "📦 File Size",
            f"{round(uploaded_file.size/1024,2)} KB"
        )

    if st.button("🚀 Start Transcription", use_container_width=True):
        # transcription code
         start_time = time.time()

         progress = st.progress(0)


         temp_path = None

         try:

            # Save uploaded audio temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
                temp_audio.write(uploaded_file.read())
                temp_path = temp_audio.name
                progress.progress(20)

            # ==========================================
            # Groq Whisper
            # ==========================================
            with st.spinner("🎤 Transcribing audio..."):

                with open(temp_path, "rb") as audio_file:

                    transcription = groq_client.audio.transcriptions.create(
                        file=(uploaded_file.name, audio_file.read()),
                        model="whisper-large-v3-turbo",
                        response_format="verbose_json",
                        language=None if language == "auto" else language,
                        temperature=0
                    )

                raw_text = transcription.text
                progress.progress(50)
            # ==========================================
            # Gemini Correction
            # ==========================================

            with st.spinner("🤖 Improving transcript..."):

                prompt = f"""
You are an expert English editor.

Correct ONLY:

- Grammar
- Spelling
- Punctuation
- Capitalization

Do NOT summarize.

Do NOT remove words.

Do NOT change meaning.

Return ONLY the corrected transcript.

Transcript:

{raw_text}
"""
                response = gemini.generate_content(prompt)

                corrected_text = response.text.strip()
                progress.progress(80)

                summary_prompt = f"""
Summarize the following transcript in 5-7 bullet points.

Transcript:

{corrected_text}
"""

                summary_response = gemini.generate_content(summary_prompt)
                summary = summary_response.text.strip()
                progress.progress(100)

                end_time = time.time()
                processing_time = round(end_time - start_time, 2)
            # ==========================================
            # Display Results
            # ==========================================
            st.success("✅ Transcription Completed!")
            st.toast("🎉 Transcript Generated Successfully!")
            st.balloons()

            st.info(f"⏱ Processing Time: {processing_time} seconds")

            # ==========================
            # Transcript
            # ==========================
            col1, col2 = st.columns(2)

            with col1:
               with st.expander("📝 Raw Transcript", expanded=True):
                 st.text_area("", raw_text, height=250)

            with col2:
                st.subheader("✨ AI Corrected Transcript")
                st.text_area(
    "Corrected Transcript",
    corrected_text,
    height=250
)

            st.divider()

            st.subheader("📋 AI Summary")

            st.markdown(f"""
<div style="
background:white;
padding:20px;
border-radius:15px;
box-shadow:0 5px 15px rgba(0,0,0,.08);
">

{summary}

</div>
""", unsafe_allow_html=True)

            # ==========================
            # Statistics
            # ==========================

            st.divider()

            st.subheader("📊 Transcript Statistics")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("📝 Total Words", len(corrected_text.split()))

            with col2:
                st.metric("🔤 Total Characters", len(corrected_text))
                col1, col2, col3 = st.columns(3)
                st.markdown("## 📥 Export Files")

            # ==========================
            # Download
            # ==========================
            # Download TXT
            # ==========================

            with col1:

                st.download_button(
                label="⬇ Download TXT",
                data=corrected_text,
                file_name="transcript.txt",
                mime="text/plain"
            )
            # Download DOCX
            # ==========================

            docx_file = create_docx(corrected_text)

            with col2:

                st.download_button(
                label="📄 Download DOCX",
                data=docx_file,
                file_name="transcript.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

            # ==========================
            # Download PDF
            # ==========================

            pdf_file = create_pdf(corrected_text)

            with col3:

                st.download_button(
                label="📕 Download PDF",
                data=pdf_file,
                file_name="transcript.pdf",
                mime="application/pdf"
            )

            # ==========================
            # Copy to Clipboard
            # ==========================

            if st.button("📋 Copy Corrected Transcript"):
                pyperclip.copy(corrected_text)
                st.success("Copied to Clipboard Successfully!")

         except Exception as e:
            st.error(f"❌ Error:\n\n{e}")

         finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
                st.markdown("---")

st.markdown("---")

st.markdown("""
<div style="
text-align:center;

padding:20px;

font-size:17px;

color:#6B7280;
">

<h3 style="color:#4F46E5;">
🚀 Speech AI
</h3>

Made with ❤️ by <b>Honey Gupta</b>

<br><br>

⚡ Groq Whisper &nbsp;&nbsp;
🤖 Gemini AI &nbsp;&nbsp;
🎈 Streamlit

</div>
""",
unsafe_allow_html=True)