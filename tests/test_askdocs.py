import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from askdocs import AskDocs  # noqa: E402
from askdocs.llm import answer_with_llm, build_prompt  # noqa: E402
from askdocs.loader import load_folder, split_markdown  # noqa: E402

ENG = AskDocs(load_folder(ROOT / "data" / "handbook"))


def test_chunks_follow_headings():
    ch = split_markdown("x", "# T\n\n## A\nfoo bar.\n\n## B\nbaz.")
    assert [c.heading for c in ch] == ["A", "B"]


def test_answer_cites_source():
    a = ENG.ask("How many days of annual leave do I get?")
    assert a.answered and "24" in a.text and a.sources == ["leave > Annual leave"]


def test_unrelated_question_is_refused():
    assert not ENG.ask("What is the dress code?").answered


def test_gibberish_is_refused():
    assert not ENG.ask("zzzz qqqq").answered


def test_never_answers_unanswerable_set():
    qs = [q for q in json.load(open(ROOT / "eval" / "questions.json")) if not q["answerable"]]
    assert not any(ENG.ask(q["q"]).answered for q in qs)


def test_retrieval_quality_floor():
    qs = [q for q in json.load(open(ROOT / "eval" / "questions.json")) if q["answerable"]]
    hit = sum(any((c.doc, c.heading) == (q["doc"], q["heading"]) for c, _ in ENG.search(q["q"], 3)) for q in qs)
    assert hit / len(qs) >= 0.9


def test_llm_mode_uses_only_retrieved_passages():
    hits = ENG.search("annual leave days", 2)
    p = build_prompt("annual leave days", hits)
    assert "24 days" in p

    class R: content = [type("B", (), {"type": "text", "text": "24 days [leave > Annual leave]"})()]
    class C:
        class messages:
            @staticmethod
            def create(**kw):
                assert "ONLY" in kw["system"]; return R()
    assert "24 days" in answer_with_llm("annual leave days", hits, C())


def test_app_smoke():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception
    at.text_input[0].set_value("How much is the referral bonus?").run()
    assert not at.exception and any("25,000" in s.value for s in at.subheader)
