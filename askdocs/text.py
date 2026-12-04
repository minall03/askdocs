"""Tokenising helpers: lowercase, drop stop words, strip simple suffixes."""
import re

STOP = set("""a an the is are was were be been am do does did can could should would will shall may might must
of to in on at for from by with about as and or but if then than that this these those it its i we you they he she
my our your their me us them what which who whom when where why how any there here not no yes get got per
""".split())


def stem(w: str) -> str:
    for suf in ("ing", "ies", "ly", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def tokens(text: str, keep_stop: bool = False) -> list[str]:
    ws = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in ws if keep_stop or w not in STOP]


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
