import streamlit as st
from tutor_core import load_kb, get_available_units_and_weeks, get_sample_questions, answer_question, generate_quiz, grade_quiz
st.set_page_config(page_title="Data Science Text Tutor & Quiz", layout="wide")
st.markdown("### P. Rameswara Anand, Asst. Professor, Dept. of CSE, Anurag University")
st.title("Data Science Using Python - Interactive Text Tutor & Quiz")
kb = load_kb("kb.json"); opts = get_available_units_and_weeks(kb)
d_idx = opts.index("Unit I") if "Unit I" in opts else 0
with st.sidebar:
    sel = st.selectbox("Filter by Unit or Lab Week", opts, index=d_idx)
    if st.session_state.get("act") != sel:
        st.session_state.update({"act": sel, "q_on": False, "qs": [], "sub": False, "sq": ""})
    st.subheader("Sample Questions")
    samples = get_sample_questions(kb, sel)
    for i, sq in enumerate(samples):
        if st.button(sq, key=f"sq_{sel}_{i}", use_container_width=True):
            st.session_state.update({"sq": sq, "q_on": False})
    st.divider()
    if st.button("Ready to take Quiz", type="primary", use_container_width=True):
        st.session_state.update({"q_on": True, "sub": False, "qs": generate_quiz(kb, sel, 10)}); st.rerun()
sec = kb["sections"][sel]; st.info("**Active Module:** " + sec["title"] + " (" + sec["kind"] + ")\n\n**Syllabus:** " + sec.get("syllabus", ""))
if not st.session_state.get("q_on", False):
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Ask a Question")
        uq = st.text_input("Type your own question or pick from Sample Questions:", value=st.session_state.get("sq", ""))
        qry = uq.strip() or (samples[0] if samples else "")
        if qry: ans, code = answer_question(kb, sel, qry); st.markdown(ans)
    with c2:
        st.subheader("Reference Python Code")
        if qry and code: st.code(code, language="python")
else:
    st.subheader("Quiz - " + sec["title"] + " (10 Randomized Questions)")
    qs = st.session_state.get("qs", []); uans = {}
    for i, q in enumerate(qs):
        st.markdown(f"**Q{i+1}.** " + q["question"])
        if q["type"]=="mcq": uans[i] = st.radio("Select:", q["options"], index=None, key=f"a_{sel}_{i}")
        elif q["type"]=="fill": uans[i] = st.text_input("Fill in the blank:", key=f"a_{sel}_{i}")
        else: uans[i] = st.text_area("Short answer:", height=80, key=f"a_{sel}_{i}")
        st.divider()
    if st.button("Submit Quiz", type="primary"):
        st.session_state["sub"] = True; st.session_state["res"] = grade_quiz(qs, uans)
    if st.session_state.get("sub", False):
        sc, tot, res = st.session_state["res"]
        st.success(f"### Score: {sc} / {tot} ({round(sc/tot*100,1)}%)")
        for i, r in enumerate(res):
            st_lbl = "Correct" if r["is_correct"] else "Incorrect"
            with st.expander(f"Q{i+1}: {st_lbl}", expanded=not r["is_correct"]):
                st.markdown("**Q:** " + r["question"] + "\n\n**Your Answer:** `" + r["user_answer"] + "`\n\n**Right Answer:** `" + r["correct_answer"] + "`\n\n**Explanation:** " + r["explanation"])
