import streamlit as st
from generator_engine import extract_text, parse_sections, build_zip_bytes
st.set_page_config(page_title="Syllabus to Tutor & Quiz Factory", layout="wide")
st.title("Syllabus-to-Tutor & Quiz Generator")
st.caption("Generate a ready-to-share Streamlit Text Tutor & 10-Question Randomized Quiz package for any subject.")
c1, c2 = st.columns(2)
with c1:
    fac = st.text_input("Faculty Name & Affiliation", value="P. Rameswara Anand, Asst. Professor, Dept. of CSE, Anurag University")
    course = st.text_input("Subject / Course Title", value="Data Science Using Python")
with c2:
    mode = st.selectbox("Course Structure Mode", ["Both (Theory + Lab)", "Theory Only", "Lab Only"])
    files = st.file_uploader("Upload Syllabus Files (PDF, DOCX, TXT)", type=["pdf","docx","txt"], accept_multiple_files=True)
pasted = st.text_area("Or paste syllabus text directly (optional):", height=140)
if st.button("Generate Tutor & Quiz Package", type="primary"):
    raw = (extract_text(files) if files else "") + "\n" + pasted
    secs = parse_sections(raw, mode)
    if not secs:
        st.error("No Units or Lab Weeks detected. Ensure headings start with Unit I, Unit 1, Week 1, or Lab-Week 1.")
    else:
        st.success(f"Parsed {len(secs)} modules: " + ", ".join(secs.keys()))
        zbytes = build_zip_bytes(fac.strip(), course.strip(), secs)
        slug = "".join(ch if ch.isalnum() else "_" for ch in course.strip()) or "Subject"
        st.download_button("Download Zipped Tutor & Quiz Folder (.zip)", data=zbytes, file_name=f"{slug}_Tutor_Quiz.zip", mime="application/zip", type="primary")
