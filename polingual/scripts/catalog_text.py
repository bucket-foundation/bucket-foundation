from collections import Counter

EDGES = "'’‘`´ʼ-‐‑"


def utf16(text):
    return len(text.encode("utf-16-le")) // 2


def part(text, token):
    return text.encode("utf-16-le")[token["start"] * 2:token["end"] * 2].decode("utf-16-le")


def span_problems(where, text, tokens):
    end = 0
    for t in tokens:
        if not end <= t["start"] < t["end"] <= utf16(text):
            return [f"{where}: token span"]
        end = t["end"]
    return []


def trim(text, token):
    word = part(text, token)
    left, right = len(word) - len(word.lstrip(EDGES)), len(word) - len(word.rstrip(EDGES))
    if left == len(word):
        return token
    out = {**token, "start": token["start"] + left, "end": token["end"] - right}
    if token.get("unmapped"):
        out["lemma"] = token["lemma"].strip(EDGES) or token["lemma"]
    return out


def page_stats(page):
    counts = Counter(t["lemma"] for t in page["tokens"] if not t.get("unmapped"))
    return {"tokens": len(page["tokens"]), "unmapped": sum("unmapped" in t for t in page["tokens"]),
            "lemmas": dict(sorted(counts.items()))}


def modes(item):
    out = ["read"] if item["pages"] else []
    if item["pages"] and all("audio" in p for p in item["pages"]):
        out.append("listen")
    return out + (["watch"] if "video" in item else [])
