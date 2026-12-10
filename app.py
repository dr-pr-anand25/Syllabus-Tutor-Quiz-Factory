import streamlit as st
from tutor_core import load_kb, get_available_units_and_weeks, get_syllabus_topics, get_topic_parts, answer_question, generate_quiz, grade_quiz

st.set_page_config(page_title="Data Science Text Tutor & Quiz", layout="wide")
st.markdown("""<style>
div.block-container{padding-top:1.1rem;padding-bottom:0.5rem;}
section[data-testid="stSidebar"] div.stButton>button{background:transparent!important;border:none!important;padding:1px 2px!important;min-height:0!important;height:auto!important;text-align:left!important;justify-content:flex-start!important;color:#1a56db!important;text-decoration:underline!important;font-size:0.88rem!important;line-height:1.25!important;box-shadow:none!important;}
section[data-testid="stSidebar"] div.stButton>button:hover{color:#0f296e!important;background:#eef2ff!important;}
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"]{gap:0.18rem!important;}
section[data-testid="stSidebar"] button[kind="primary"]{background:#d93025!important;color:#fff!important;text-decoration:none!important;padding:0.45rem 0.75rem!important;justify-content:center!important;margin-top:0.4rem!important;}
</style>""", unsafe_allow_html=True)

st.markdown("#### P. Rameswara Anand, Asst. Professor, Dept. of CSE, Anurag University")
st.markdown("## Data Science Using Python - Interactive Text Tutor & Quiz")

kb = load_kb("kb.json")
opts = get_available_units_and_weeks(kb)
d_idx = opts.index("Unit I") if "Unit I" in opts else 0

with st.sidebar:
    sel = st.selectbox("Filter by Unit or Lab Week", opts, index=d_idx)
    if st.session_state.get("act") != sel:
        st.session_state.update({"act": sel, "q_on": False, "qs": [], "sub": False, "t_idx": 0, "custom_q": ""})
    st.markdown("**Syllabus Topics**")
    topics = get_syllabus_topics(kb, sel)
    for i, t in enumerate(topics):
        if st.button(f"{i+1}. {t['name']}", key=f"tp_{sel}_{i}"):
            st.session_state.update({"t_idx": i, "q_on": False, "custom_q": ""})
    if st.button("Ready to take Quiz", type="primary", use_container_width=True):
        st.session_state.update({"q_on": True, "sub": False, "qs": generate_quiz(kb, sel, 10)})
        st.rerun()

sec = kb["sections"][sel]
if not st.session_state.get("q_on", False):
    uq = st.text_input("Ask your own question (or click any Syllabus Topic on the left):", value=st.session_state.get("custom_q", ""))
    if uq.strip():
        title, body, code, cl = answer_question(kb, sel, uq.strip())
    else:
        idx = min(st.session_state.get("t_idx", 0), len(topics) - 1)
        title, body, code, cl = get_topic_parts(topics[idx])
    st.markdown(f"### {title}")
    st.markdown(body)
    if code:
        c_left, c_right = st.columns([1, 1.15])
        with c_left:
            st.markdown("**Python Program:**")
            st.code(code, language="python")
        with c_right:
            st.markdown("**Line-by-Line Explanation:**")
            st.markdown("\n".join("- " + ln for ln in cl) if cl else "Executes the Python snippet.")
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
