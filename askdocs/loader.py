"""Load markdown/text files and split them into heading-sized chunks."""
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    doc: str
    heading: str
    text: str

    @property
    def cite(self) -> str:
        return f"{self.doc} > {self.heading}"


def split_markdown(name: str, raw: str) -> list[Chunk]:
    chunks, title, head, buf = [], name, None, []

    def flush():
        body = " ".join(" ".join(buf).split())
        if body:
            chunks.append(Chunk(name, head or title, body))

    for line in raw.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            flush(); buf = []; head = line[3:].strip()
        else:
            buf.append(line)
    flush()
    return chunks


def load_folder(folder: str | Path) -> list[Chunk]:
    out: list[Chunk] = []
    for p in sorted(Path(folder).glob("*.md")) + sorted(Path(folder).glob("*.txt")):
        out += split_markdown(p.stem, p.read_text(encoding="utf-8"))
    return out
