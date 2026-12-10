import json, random, re
def load_kb(p="kb.json"):
    return json.load(open(p, encoding="utf-8"))
def get_available_units_and_weeks(kb):
    return [k for k in kb["sections"] if k.upper() != "ALL"]
def get_sample_questions(kb, s):
    return kb["sections"][s]["sample_questions"]
def answer_question(kb, s, q):
    words = [w for w in re.findall(r"\w+", q.lower()) if len(w) > 2 and w not in {"what","are","the","for","and","how","explain","show","python","code","stages","types"}]
    if "stage" in q.lower() or "lifecycle" in q.lower() or "crisp" in q.lower(): words += ["lifecycle","crisp","phases"]
    best, best_sec, bs = None, None, 0
    for sk, sec in kb["sections"].items():
        for t in sec["topics"]:
            blob = (t["name"] + " " + t["summary"] + " " + " ".join(t["key_points"]) + " " + sec.get("syllabus","")).lower()
            sc = sum(2 if w in t["name"].lower() else 1 for w in words if w in blob) + (0.5 if sk == s else 0)
            if sc > bs: bs, best, best_sec = sc, t, sec
    if not best:
        sec = kb["sections"][s]; best, best_sec = sec["topics"][0], sec
    return "### " + best_sec["title"] + " - " + best["name"] + "\n\n" + best["summary"] + "\n\n" + "\n".join("- "+p for p in best["key_points"]), best["code_example"]
def generate_quiz(kb, s, n=10):
    b = [dict(x) for x in kb["sections"][s]["quiz_bank"]]; random.shuffle(b)
    for q in b[:n]:
        if q["type"]=="mcq": q["options"] = random.sample(q["options"], len(q["options"]))
    return b[:n]
def grade_quiz(qs, ans):
    sc, res = 0, []
    for i, q in enumerate(qs):
        u = str(ans.get(i) or "").strip(); ca = str(q["answer"]).strip()
        ok = (u.lower()==ca.lower()) if q["type"]!="short" else (len(u)>=8 and any(k in u.lower() for k in q.get("keywords",[])))
        sc += int(ok); res.append({"question":q["question"],"user_answer":u or "(Blank)","correct_answer":ca,"is_correct":ok,"explanation":q["explanation"]})
    return sc, len(qs), res
