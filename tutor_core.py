import json, random, re

def load_kb(p="kb.json"):
    return json.load(open(p, encoding="utf-8"))

def get_available_units_and_weeks(kb):
    return [k for k in kb["sections"] if k.upper() != "ALL"]

def get_syllabus_topics(kb, s):
    return kb["sections"][s]["topics"]

def explain_line_plain(line):
    s = line.strip()
    if not s or s.startswith("#"):
        return "A comment explaining what this step does; Python ignores it during execution."
    if s.startswith("import ") or s.startswith("from "):
        return f"Loads the required Python library ({s}) so we can use its built-in functions."
    if "DataFrame(" in s:
        return "Creates a 2-dimensional tabular Pandas DataFrame with labeled rows and columns."
    if "Series(" in s:
        return "Creates a 1-dimensional labeled Pandas Series array."
    if "arange(" in s or "reshape(" in s:
        return "Generates a sequence of numbers and reshapes it into a multi-dimensional NumPy matrix."
    if "linalg." in s:
        return "Performs a linear algebra calculation (such as determinant, inverse, eigenvalues, or solving equations)."
    if "pivot_table(" in s:
        return "Reshapes long data into a 2D summary table grouped by rows and columns."
    if "merge(" in s:
        return "Combines two DataFrames together using a shared key column, similar to a SQL join."
    if "fillna(" in s or "interpolate(" in s or "drop_duplicates(" in s:
        return "Cleans the dataset by filling missing gaps, interpolating values, or removing duplicate rows."
    if "quantile(" in s or "percentile(" in s:
        return "Calculates quartile boundaries (25th and 75th percentiles) to measure spread and detect outliers."
    if "ols(" in s:
        return "Fits an Ordinary Least Squares (OLS) linear regression model to estimate the relationship between variables."
    if "corr(" in s:
        return "Computes the pairwise Pearson correlation matrix (-1 to +1) across numeric columns."
    if "print(" in s:
        return "Displays the computed result on the screen so you can inspect the output."
    if "=" in s:
        lhs = s.split("=")[0].strip()
        return f"Computes the expression on the right and stores the result inside `{lhs}`."
    return f"Executes this Python operation: `{s}`."

def get_topic_parts(t):
    title = t["name"]
    body = f"**Concept Overview:** {t['summary']}\n\n**Key Points:**\n" + "\n".join("- " + p for p in t["key_points"])
    if t.get("example_text"):
        body += f"\n\n**Example:** {t['example_text']}"
    ce = t.get("code_example")
    code = ce.strip() if isinstance(ce, str) else ""
    raw_lines = code.splitlines() if code else []
    saved = t.get("code_lines") if isinstance(t.get("code_lines"), list) else []
    clean_saved = [x.split("->", 1)[1].strip() if "->" in x else x for x in saved]
    explanations = []
    for idx, ln in enumerate(raw_lines):
        if idx < len(clean_saved) and clean_saved[idx]:
            explanations.append(clean_saved[idx])
        else:
            explanations.append(explain_line_plain(ln))
    return title, body, raw_lines, explanations

def answer_question(kb, s, q):
    words = [w for w in re.findall(r"\w+", q.lower()) if len(w) > 2 and w not in {"what","are","the","for","and","how","explain","show","python","code"}]
    best, bsec, bs = None, None, 0
    for sk, sec in kb["sections"].items():
        for t in sec["topics"]:
            blob = (t["name"] + " " + t["summary"] + " " + " ".join(t["key_points"])).lower()
            sc = sum(2 if w in t["name"].lower() else 1 for w in words if w in blob) + (0.5 if sk == s else 0)
            if sc > bs:
                bs, best, bsec = sc, t, sec
    if not best:
        bsec = kb["sections"][s]
        best = bsec["topics"][0]
    return get_topic_parts(best)

def generate_quiz(kb, s, n=10):
    b = [dict(x) for x in kb["sections"][s]["quiz_bank"]]
    random.shuffle(b)
    for q in b[:n]:
        if q["type"] == "mcq":
            q["options"] = random.sample(q["options"], len(q["options"]))
    return b[:n]

def grade_quiz(qs, ans):
    sc, res = 0, []
    for i, q in enumerate(qs):
        u = str(ans.get(i) or "").strip()
        ca = str(q["answer"]).strip()
        ok = (u.lower() == ca.lower()) if q["type"] != "short" else (len(u) >= 8 and any(k in u.lower() for k in q.get("keywords", [])))
        sc += int(ok)
        res.append({"question": q["question"], "user_answer": u or "(Blank)", "correct_answer": ca, "is_correct": ok, "explanation": q["explanation"]})
    return sc, len(qs), res
