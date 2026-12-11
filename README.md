# Syllabus-to-Tutor & Quiz Generator (Factory)

Generate a complete, ready-to-share Streamlit Text Tutor & 10-Question Randomized Quiz package (`.zip`) for any subject syllabus (Theory Only, Lab Only, or Both).

## Features
- **Custom Faculty Branding:** Enter any faculty name, designation, department, institution, and course title.
- **Flexible Syllabus Input:** Supports **Theory Only**, **Lab Only**, or **Both (Theory + Lab)** from `.pdf`, `.docx`, `.txt`, or pasted syllabus text.
- **One-Click Downloadable `.zip`:** Packages `app.py`, `tutor_core.py`, `kb.json`, `requirements.txt`, and `Run_Tutor.bat` with interactive hover-to-explain code blocks and 10-question randomized quizzes.

## How to Deploy on Streamlit Community Cloud
1. Go to https://streamlit.io and sign in with GitHub.
2. Click **Create app** -> select **dr-pr-anand25/Syllabus-Tutor-Quiz-Factory**, branch **master**, and Main file path **factory_app.py**.
3. Click **Deploy** to open the generator web app.

## How to Run Generated `.zip` Locally (Windows)
1. Extract the downloaded `[Subject]_Tutor_Quiz.zip` folder.
2. Double-click **Run_Tutor.bat** (automatically creates `.venv`, installs `streamlit`, and opens the app).
