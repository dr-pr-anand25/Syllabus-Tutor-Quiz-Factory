import io, json, re, zipfile
def extract_text(uploaded_files):
    chunks = []
    for f in uploaded_files:
        name = f.name.lower(); raw = f.read()
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            r = PdfReader(io.BytesIO(raw))
            chunks.append("\n".join(p.extract_text() or "" for p in r.pages))
        elif name.endswith(".docx"):
            import docx
            d = docx.Document(io.BytesIO(raw))
            chunks.append("\n".join(p.text for p in d.paragraphs))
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
        syl = " ".join(x.strip() for x in buf if x.strip()) or cur_t
        pts = [p.strip(" -Ã¢â‚¬Â¢") for p in re.split(r"[\-\Ã¢â‚¬â€œ\Ã¢â‚¬Â¢;,\n]+", syl) if len(p.strip()) > 4][:6] or [cur_t]
        qb = []
        for idx, pt in enumerate(pts):
            qb.append({"type":"mcq","question":f"[{cur_k}] Which concept belongs to {pt}?","options":[pt,"Unrelated hardware BIOS setting","Deprecated legacy floppy driver","Manual binary punchcard entry"],"answer":pt,"explanation":f"Covered under {cur_k}: {syl[:160]}"})
            w = pt.split()
            if len(w) >= 2: qb.append({"type":"fill","question":f"[{cur_k} Fill] Complete: {w[0]} _____ " + " ".join(w[2:]),"answer":w[1],"explanation":pt})
            qb.append({"type":"short","question":f"[{cur_k} Short] Briefly explain {pt}.","answer":f"{pt} is a core topic in {cur_k}.","keywords":[x.lower() for x in w if len(x)>3][:3],"explanation":syl[:180]})
        while len(qb) < 10: qb.extend(qb[:10-len(qb)])
        code = f"# {cur_k}: {pts[0]}\nprint(\x27Practicing {cur_k}\x27)" if is_lab else ""
        secs[cur_k] = {"kind":"Lab" if is_lab else "Theory","title":f"{cur_k}: {cur_t or pts[0]}","syllabus":syl,"topics":[{"name":p,"summary":f"{p} Ã¢â‚¬â€ covered in {cur_k}.","key_points":pts[:4],"code_example":code} for p in pts[:4]],"sample_questions":[f"Explain {p} in {cur_k}." for p in pts[:4]],"quiz_bank":qb[:15]}
    for line in text.splitlines():
        m = pat.match(line.strip())
        if m:
            flush()
            raw_k = m.group(1).strip().title()
            cur_k = ("Lab-" + raw_k) if raw_k.lower().startswith("week") else raw_k
            cur_t = m.group(2).strip(); buf = [cur_t] if cur_t else []
        elif cur_k: buf.append(line)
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
