import html, json
import streamlit as st
import streamlit.components.v1 as components
from tutor_core import load_kb, get_available_units_and_weeks, get_syllabus_topics, get_topic_parts, answer_question, generate_quiz, grade_quiz

st.set_page_config(page_title="Data Science Text Tutor & Quiz", layout="wide")
st.markdown("""<style>
div.block-container{padding-top:1.5rem;padding-bottom:0.5rem;}
section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]{background:transparent!important;border:none!important;padding:1px 2px!important;min-height:0!important;height:auto!important;text-align:left!important;justify-content:flex-start!important;color:#1a56db!important;text-decoration:underline!important;font-size:0.86rem!important;line-height:1.25!important;box-shadow:none!important;}
section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]:hover{color:#0f296e!important;background:#eef2ff!important;}
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"]{gap:0.15rem!important;}
section[data-testid="stSidebar"] button[data-testid="baseButton-primary"]{background:#d93025!important;color:#ffffff!important;border:1px solid #b3261e!important;border-radius:6px!important;text-decoration:none!important;padding:0.42rem 0.75rem!important;justify-content:center!important;margin-top:0.35rem!important;font-weight:600!important;}
.fac-footer{margin-top:1.1rem;padding-top:0.5rem;border-top:1px solid #e2e8f0;font-size:0.74rem;color:#64748b;line-height:1.3;}
</style>""", unsafe_allow_html=True)

st.markdown("## Data Science Using Python - Interactive Text Tutor & Quiz")

kb = load_kb("kb.json")
opts = get_available_units_and_weeks(kb)
d_idx = opts.index("Unit I") if "Unit I" in opts else 0

with st.sidebar:
    sel = st.selectbox("Filter by Unit or Lab Week", opts, index=d_idx)
    if st.session_state.get("act") != sel:
        st.session_state.update({"act": sel, "mode": "topic", "qs": [], "sub": False, "t_idx": 0, "custom_q": ""})
    st.markdown("**Syllabus Topics**")
    topics = get_syllabus_topics(kb, sel)
    for i, t in enumerate(topics):
        if st.button(f"{i+1}. {t['name']}", key=f"tp_{sel}_{i}"):
            st.session_state.update({"t_idx": i, "mode": "topic", "custom_q": ""})
    if st.button("Ready to take Quiz", type="primary", use_container_width=True):
        st.session_state.update({"mode": "quiz", "sub": False, "qs": generate_quiz(kb, sel, 10)})
        st.rerun()
    if st.button("Ask your own question", type="primary", use_container_width=True):
        st.session_state.update({"mode": "ask", "custom_q": ""})
        st.rerun()
    st.markdown('<div class="fac-footer">P. Rameswara Anand, Asst. Professor, Dept. of CSE, Anurag University</div>', unsafe_allow_html=True)

def render_hover_code(lines, exps):
    rows = []
    for idx, ln in enumerate(lines):
        esc = html.escape(ln) if ln.strip() else "&nbsp;"
        rows.append(f'<div class="cline" data-idx="{idx}" onmouseenter="showExp({idx})"><span class="lno">{idx+1}</span><code>{esc}</code></div>')
    exps_json = json.dumps(exps)
    first_exp = html.escape(exps[0]) if exps else ""
    widget = f"""
    <div style="display:flex;gap:14px;font-family:system-ui,-apple-system,sans-serif;align-items:stretch;">
      <div style="flex:1.15;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;padding:8px;">
        <div style="font-size:12px;font-weight:600;color:#475569;margin-bottom:6px;">Python Program (Hover any line to explain):</div>
        {''.join(rows)}
      </div>
      <div style="flex:1;background:#eff6ff;border:1px solid #93c5fd;border-radius:8px;padding:12px;display:flex;flex-direction:column;justify-content:center;">
        <div id="exp-title" style="font-size:12px;font-weight:700;color:#1d4ed8;margin-bottom:6px;">Line 1 Explanation</div>
        <div id="exp-body" style="font-size:14px;color:#0f172a;line-height:1.45;">{first_exp}</div>
      </div>
    </div>
    <style>
      .cline{{padding:4px 8px;border-radius:4px;cursor:pointer;font-family:ui-monospace,Consolas,monospace;font-size:13px;white-space:pre;color:#0f172a;}}
      .cline:hover,.cline.active{{background:#dbeafe;color:#1e3a8a;font-weight:600;}}
      .lno{{display:inline-block;width:22px;color:#94a3b8;user-select:none;}}
    </style>
    <script>
      const exps = {exps_json};
      const cls = document.querySelectorAll('.cline');
      if(cls.length) cls[0].classList.add('active');
      function showExp(i){{
        cls.forEach(el => el.classList.remove('active'));
        if(cls[i]) cls[i].classList.add('active');
        document.getElementById('exp-title').innerText = 'Line ' + (i + 1) + ' Explanation';
        document.getElementById('exp-body').innerText = exps[i] || '';
      }}
    </script>
    """
    components.html(widget, height=max(135, len(lines) * 32 + 55))

sec = kb["sections"][sel]
mode = st.session_state.get("mode", "topic")

if mode == "topic":
    idx = min(st.session_state.get("t_idx", 0), len(topics) - 1)
    title, body, raw_lines, exps = get_topic_parts(topics[idx])
    st.markdown(f"### {title}")
    st.markdown(body)
    if raw_lines:
        render_hover_code(raw_lines, exps)
elif mode == "ask":
    st.subheader("Ask Your Own Question")
    uq = st.text_input("Type your question about any topic in this course and press Enter:", value=st.session_state.get("custom_q", ""))
    if uq.strip():
        st.session_state["custom_q"] = uq.strip()
        title, body, raw_lines, exps = answer_question(kb, sel, uq.strip())
        st.markdown(f"### {title}")
        st.markdown(body)
        if raw_lines:
            render_hover_code(raw_lines, exps)
else:
    st.subheader(f"Quiz - {sec['title']} (10 Randomized Questions)")
    qs = st.session_state.get("qs", [])
    uans = {}
    for i, q in enumerate(qs):
        st.markdown(f"**Q{i+1}.** {q['question']}")
        if q["type"] == "mcq":
            uans[i] = st.radio("Select:", q["options"], index=None, key=f"a_{sel}_{i}")
        elif q["type"] == "fill":
            uans[i] = st.text_input("Fill in the blank:", key=f"a_{sel}_{i}")
        else:
            uans[i] = st.text_area("Short answer:", height=70, key=f"a_{sel}_{i}")
        st.divider()
    if st.button("Submit Quiz", type="primary"):
        st.session_state["sub"] = True
        st.session_state["res"] = grade_quiz(qs, uans)
    if st.session_state.get("sub", False):
        sc, tot, res = st.session_state["res"]
        st.success(f"### Score: {sc} / {tot} ({round(sc/tot*100, 1)}%)")
        for i, r in enumerate(res):
            st_lbl = "Correct" if r["is_correct"] else "Incorrect"
            with st.expander(f"Q{i+1}: {st_lbl}", expanded=not r["is_correct"]):
                st.markdown(f"**Q:** {r['question']}\n\n**Your Answer:** `{r['user_answer']}`\n\n**Right Answer:** `{r['correct_answer']}`\n\n**Explanation:** {r['explanation']}")
