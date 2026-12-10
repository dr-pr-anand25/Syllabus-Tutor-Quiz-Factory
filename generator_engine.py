import io, json, re, zipfile

def extract_text(uploaded_files):
    chunks = []
    for f in uploaded_files:
        name = f.name.lower(); raw = f.read()
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            chunks.append("\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages))
        elif name.endswith(".docx"):
            import docx
            chunks.append("\n".join(p.text for p in docx.Document(io.BytesIO(raw)).paragraphs))
        else:
            chunks.append(raw.decode("utf-8", errors="ignore"))
    return "\n".join(chunks)

def parse_sections(text, mode):
    secs = {}
    pat = re.compile(r"(?im)^(unit[\s\-]*[ivx0-9]+|week[\s\-]*[0-9]+|lab[\s\-]*week[\s\-]*[0-9]+)\s*[:\.\-]?\s*(.*)$")
    cur_k, cur_t, buf = None, "", []
    def flush():
        if not cur_k: return
        is_lab = "week" in cur_k.lower()
        if mode == "Theory Only" and is_lab: return
        if mode == "Lab Only" and not is_lab: return
        raw_lines = [x.strip() for x in buf if x.strip()]
        syl = " ".join(raw_lines) or cur_t
        parts = re.split(r"\s*[-\–\•;]\s*|\n+|(?=\b[a-z]\.\s)|(?=\b\d+\.\s)", syl)
        pts = [p.strip(" .:-") for p in parts if len(p.strip(" .:-")) > 3] or [cur_t]
        topics, qb = [], []
        for pt in pts:
            code = f"# {cur_k}: {pt}\nimport pandas as pd\nprint('Executing: {pt}')" if is_lab else ""
            cl = [f"`import pandas as pd` -> Imports Pandas library.", f"`print(...)` -> Outputs result for {pt}."] if is_lab else []
            topics.append({
                "name": pt,
                "summary": f"**{pt}** is a core syllabus topic under **{cur_k}**, covering key concepts, rules, and practical workflow.",
                "key_points": [f"Core concept: {pt}", f"Part of {cur_k} syllabus", "Connects theory with practical application"],
                "example_text": f"In a practical {cur_k} scenario, **{pt}** is used to structure, process, or evaluate data.",
                "code_example": code,
                "code_lines": cl
            })
            qb.append({"type": "mcq", "question": f"[{cur_k}] Which statement best describes {pt}?", "options": [f"{pt} is a core topic in {cur_k}.", "It is an unrelated hardware BIOS tool.", "It replaces all SQL databases.", "It skips validation."], "answer": f"{pt} is a core topic in {cur_k}.", "explanation": f"Syllabus topic in {cur_k}: {pt}"})
            w = pt.split()
            if len(w) >= 2:
                qb.append({"type": "fill", "question": f"[{cur_k} Fill] Complete: {w[0]} _____ " + " ".join(w[2:]), "answer": w[1], "explanation": pt})
            qb.append({"type": "short", "question": f"[{cur_k} Short] Briefly explain {pt}.", "answer": f"{pt} is a core concept in {cur_k}.", "keywords": [x.strip(".,()").lower() for x in w if len(x) > 3][:3], "explanation": pt})
        while len(qb) < 10:
            qb.extend(qb[:10 - len(qb)])
        secs[cur_k] = {"kind": "Lab" if is_lab else "Theory", "title": f"{cur_k}: {cur_t or pts[0]}", "syllabus": syl, "topics": topics, "sample_questions": [f"Explain {p}" for p in pts], "quiz_bank": qb[:15]}
    for line in text.splitlines():
        m = pat.match(line.strip())
        if m:
            flush()
            rk = m.group(1).strip().title()
            cur_k = ("Lab-" + rk) if rk.lower().startswith("week") else rk
            cur_t = m.group(2).strip(); buf = [cur_t] if cur_t else []
        elif cur_k:
            buf.append(line)
    flush()
    return secs

def build_zip_bytes(faculty_line, course_title, secs):
    kb = {"sections": secs}
    core = open("tutor_core.py", encoding="utf-8").read()
    app = open("app.py", encoding="utf-8").read()
    app = app.replace("P. Rameswara Anand, Asst. Professor, Dept. of CSE, Anurag University", faculty_line)
    app = app.replace("Data Science Using Python - Interactive Text Tutor & Quiz", f"{course_title} - Interactive Text Tutor & Quiz")
    bat = "@echo off\ncd /d \"%~dp0\"\nif not exist \".venv\" (\n  python -m venv .venv\n  call .venv\\Scripts\\activate.bat\n  pip install -r requirements.txt\n) else (\n  call .venv\\Scripts\\activate.bat\n)\nstreamlit run app.py\npause\n"
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("kb.json", json.dumps(kb, indent=2))
        z.writestr("tutor_core.py", core)
        z.writestr("app.py", app)
        z.writestr("requirements.txt", "streamlit>=1.35.0\n")
        z.writestr("Run_Tutor.bat", bat)
    return bio.getvalue()
