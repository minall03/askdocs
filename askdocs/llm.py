"""Optional LLM mode: the model may only use the retrieved passages. The caller supplies their own API key."""
SYSTEM = ("Answer using ONLY the passages provided. Cite the passage names in square brackets. "
          "If the passages do not contain the answer, say you cannot find it. Never guess.")


def build_prompt(question: str, hits) -> str:
    ctx = "\n\n".join(f"[{c.cite}]\n{c.text}" for c, _ in hits)
    return f"Passages:\n{ctx}\n\nQuestion: {question}"


def answer_with_llm(question, hits, client, model="claude-sonnet-4-5"):
    r = client.messages.create(model=model, max_tokens=400, system=SYSTEM,
                               messages=[{"role": "user", "content": build_prompt(question, hits)}])
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
