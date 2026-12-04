# AskDocs

Ask questions about a set of documents. Every answer shows the section it came from, with the supporting sentences highlighted. If the documents do not cover the question, it refuses instead of guessing.

**Live app:** https://askdocs-nc.streamlit.app

**Question:** can a small, transparent document Q&A system be trusted, meaning it answers from the text, shows its evidence and says "not covered" when it should?

## How it works
1. Documents are split into sections at each heading.
2. Sections are ranked against the question with BM25, a standard keyword-ranking method, written from scratch in `askdocs/engine.py`.
3. The answer is the best-matching sentences from the top section, quoted word for word. Nothing is generated, so nothing can be invented.
4. **Refusal rule:** if the best section contains half or fewer of the question's content words, the app says the documents do not cover it.
5. Optional LLM mode (`askdocs/llm.py`): the model is told to use only the retrieved passages. It needs your own API key, which is never stored in this repo. This mode is tested with a mock and has not been measured here.

## Results on 30 questions (`eval/run_eval.py`)
24 answerable questions, 6 that the handbook does not cover.

| Measure | Result |
|---|---|
| Right section ranked first | 95.8% (23 of 24) |
| Right section in top 3 | 100% |
| Answered when it should | 95.8% |
| Correctly refused the 6 uncovered questions | 6 of 6 |

**Known misses, kept in on purpose:**
- "How many days a week can I work remotely?" ranks the wrong section first. The text says "3 days in the office and 2 days remote", and keyword matching does not connect "a week" to that.
- "How long must passwords be?" finds the right section but refuses, because the text says "at least 14 characters" and never uses the word "long".

Both are the usual weakness of keyword search: it does not understand meaning. Embedding-based retrieval would help and is the next step.

## Limits
- The sample handbook is **fictional** (an invented company, written for this project). The 30 questions were written by me, so results are indicative, not a benchmark.
- Answers are quoted sentences, so questions needing arithmetic or combining two sections will not be answered well.
- Only `.md` and `.txt` files; no PDFs yet.

## Run it
```
pip install -r requirements.txt
streamlit run app.py
python eval/run_eval.py
python -m pytest -q
```
Uploaded files stay in the browser session. CI runs the evaluation and 8 tests on every push.

MIT licence.
