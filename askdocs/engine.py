"""BM25 retrieval plus an extractive answer that cites its source, and refuses when the evidence is thin."""
import math
from collections import Counter
from dataclasses import dataclass, field

from .loader import Chunk
from .text import sentences, tokens

MIN_COVERAGE = 0.5  # share of the question's content words the best chunk must contain (strictly more than this)


@dataclass
class Answer:
    text: str
    answered: bool
    sources: list[str] = field(default_factory=list)
    coverage: float = 0.0
    hits: list[tuple[Chunk, float]] = field(default_factory=list)


class AskDocs:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.toks = [tokens(c.heading + " " + c.text) for c in chunks]
        self.tf = [Counter(t) for t in self.toks]
        n = len(chunks)
        self.avg = sum(len(t) for t in self.toks) / max(n, 1)
        df = Counter(w for t in self.toks for w in set(t))
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        q = tokens(query)
        scores = []
        for i, tf in enumerate(self.tf):
            s, dl = 0.0, len(self.toks[i])
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg))
            scores.append(s)
        order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [(self.chunks[i], scores[i]) for i in order if scores[i] > 0]

    def ask(self, question: str, k: int = 3) -> Answer:
        q = set(tokens(question))
        hits = self.search(question, k)
        if not q or not hits:
            return Answer("I could not find anything about that in the documents.", False, hits=hits)
        best = hits[0][0]
        cov = len(q & set(tokens(best.heading + " " + best.text))) / len(q)
        if cov <= MIN_COVERAGE:
            return Answer("The documents do not seem to cover that, so I will not guess.", False, coverage=cov, hits=hits)
        sents = sentences(best.text)
        ranked = sorted(sents, key=lambda s: -len(q & set(tokens(s))))
        pick = [s for s in ranked[:2] if q & set(tokens(s))]
        pick.sort(key=sents.index)
        return Answer(" ".join(pick), True, [best.cite], cov, hits)
