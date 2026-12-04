"""AskDocs: ask questions about a document set; every answer shows its source with the supporting sentence highlighted."""
import html
from pathlib import Path

import streamlit as st

from askdocs import AskDocs
from askdocs.loader import load_folder, split_markdown
from askdocs.text import sentences, tokens

st.set_page_config(page_title="AskDocs", page_icon=":page_facing_up:", layout="centered")
st.markdown("""<style>
.mark{background:#FFE45E;padding:1px 3px;border-radius:2px}
.src{border-left:4px solid #1B2A41;padding:8px 16px;margin:8px 0 18px;background:#F3F5F8;line-height:1.7}
.cite{font-size:.85rem;color:#44546A;margin-bottom:4px}
.refuse{border:2px dashed #9AA7B8;padding:12px 16px;border-radius:4px}
</style>""", unsafe_allow_html=True)

st.title("AskDocs")
st.caption("Answers come only from the documents, with the source shown. If the documents do not say, it says so.")

root = Path(__file__).parent
with st.sidebar:
    st.header("Documents")
    up = st.file_uploader("Add your own .md or .txt files", type=["md", "txt"], accept_multiple_files=True)
    use_sample = st.checkbox("Include sample handbook (fictional company)", value=True)
    st.caption("Uploads stay in this session only.")


@st.cache_resource
def sample():
    return load_folder(root / "data" / "handbook")


chunks = list(sample()) if use_sample else []
for f in up or []:
    chunks += split_markdown(Path(f.name).stem, f.getvalue().decode("utf-8", "ignore"))
if not chunks:
    st.info("Add a document in the sidebar or turn on the sample handbook.")
    st.stop()
eng = AskDocs(chunks)
st.sidebar.write(f"{len(chunks)} sections loaded")

q = st.text_input("Ask a question", placeholder="How many days of annual leave do I get?")
if q:
    a = eng.ask(q)
    if not a.answered:
        st.markdown(f'<div class="refuse">{html.escape(a.text)}</div>', unsafe_allow_html=True)
        if a.hits:
            st.caption("Closest section, shown so you can check: " + a.hits[0][0].cite)
    else:
        st.subheader(a.text)
        chunk = a.hits[0][0]
        qt = set(tokens(q)); best = set(tokens(a.text))
        parts = []
        for s in sentences(chunk.text):
            esc = html.escape(s)
            parts.append(f'<span class="mark">{esc}</span>' if set(tokens(s)) & qt and s in a.text else esc)
        st.markdown(f'<div class="cite">Source: {html.escape(chunk.cite)}</div><div class="src">{" ".join(parts)}</div>', unsafe_allow_html=True)
        st.caption(f"Question words found in this section: {a.coverage:.0%}")
    with st.expander("Other sections considered"):
        for c, s in a.hits:
            st.write(f"{c.cite} (score {s:.2f})")
