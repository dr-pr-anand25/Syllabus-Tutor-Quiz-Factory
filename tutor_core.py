import json, random, re
def load_kb(p="kb.json"):
    return json.load(open(p, encoding="utf-8"))
def get_available_units_and_weeks(kb):
    return [k for k in kb["sections"] if k.upper() != "ALL"]
def get_syllabus_topics(kb, s):
    return kb["sections"][s]["topics"]
def format_topic_detail(sec, t):
    md = "### " + sec["title"] + " - " + t["name"] + "\n\n**Concept Overview:** " + t["summary"] + "\n\n**Key Points:**\n" + "\n".join("- " + p for p in t["key_points"])
    if t.get("example_text"):
        md += "\n\n**Example:** " + t["example_text"]
    if t.get("code_example") and t["code_example"].strip():
        md += "\n\n**Python Example:**\n```python\n" + t["code_example"] + "\n```"
        if t.get("code_lines"):
            md += "\n\n**Line-by-Line Code Explanation:**\n" + "\n".join("- " + ln for ln in t["code_lines"])
    return md
def answer_question(kb, s, q):
    words = [w for w in re.findall(r"\w+", q.lower()) if len(w) > 2 and w not in {"what","are","the","for","and","how","explain","show","python","code"}]
    best, bsec, bs = None, None, 0
    for sk, sec in kb["sections"].items():
        for t in sec["topics"]:
            blob = (t["name"] + " " + t["summary"] + " " + " ".join(t["key_points"])).lower()
            sc = sum(2 if w in t["name"].lower() else 1 for w in words if w in blob) + (0.5 if sk == s else 0)
            if sc > bs: bs, best, bsec = sc, t, sec
    if not best: bsec = kb["sections"][s]; best = bsec["topics"][0]
    return format_topic_detail(bsec, best)
def generate_quiz(kb, s, n=10):
    b = [dict(x) for x in kb["sections"][s]["quiz_bank"]]; random.shuffle(b)
    for q in b[:n]:
        if q["type"] == "mcq": q["options"] = random.sample(q["options"], len(q["options"]))
    return b[:n]
def grade_quiz(qs, ans):
    sc, res = 0, []
    for i, q in enumerate(qs):
        u = str(ans.get(i) or "").strip(); ca = str(q["answer"]).strip()
        ok = (u.lower()==ca.lower()) if q["type"]!="short" else (len(u)>=8 and any(k in u.lower() for k in q.get("keywords",[])))
        sc += int(ok); res.append({"question":q["question"],"user_answer":u or "(Blank)","correct_answer":ca,"is_correct":ok,"explanation":q["explanation"]})
    return sc, len(qs), res
