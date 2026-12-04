"""Measures retrieval and refusal on a fixed question set. Run: python eval/run_eval.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from askdocs import AskDocs  # noqa: E402
from askdocs.loader import load_folder  # noqa: E402

qs = json.load(open(ROOT / "eval" / "questions.json"))
eng = AskDocs(load_folder(ROOT / "data" / "handbook"))
ans = [q for q in qs if q["answerable"]]; una = [q for q in qs if not q["answerable"]]
top1 = top3 = answered = 0; missed = []
for q in ans:
    a = eng.ask(q["q"], k=3)
    ok = [(c.doc, c.heading) for c, _ in a.hits]
    t1 = bool(ok) and ok[0] == (q["doc"], q["heading"]); t3 = (q["doc"], q["heading"]) in ok
    top1 += t1; top3 += t3; answered += a.answered
    if not (t1 and a.answered): missed.append(q["q"])
wrong = [q["q"] for q in una if eng.ask(q["q"]).answered]
res = {"answerable": len(ans), "retrieval_top1": round(top1 / len(ans), 3), "retrieval_top3": round(top3 / len(ans), 3),
       "answered_when_answerable": round(answered / len(ans), 3), "unanswerable": len(una),
       "correct_refusals": round(1 - len(wrong) / len(una), 3), "missed_questions": missed, "should_have_refused": wrong}
json.dump(res, open(ROOT / "eval" / "results.json", "w"), indent=2)
print(json.dumps(res, indent=2))
