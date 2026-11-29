import re

ONE_PAIR = ("cp1252",)
RUN_PAIRS = ("cp1251", "cp1256", "mac_roman")
SIGNS = re.compile("[�\x80-\x9f]")
ENTITY = re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z]{2,8});")
CUT_PAIR = re.compile(r"(?<![^\W\d_A-ZÀ-Þ])[ÃÂ](?=\s|$)|(?<=[a-zà-ÿ])[ÃÂ]")
LOST_LETTER = re.compile(r"(?<=[a-zà-ÿ])\?(?=[a-zà-ÿ])")
URL = re.compile(r"\S*(?:://|www\.|\.com/|\.aspx?\?)\S*")
CLOSING = re.compile("(?<=[ß-ï])[“”‘’–—…«»]+")
MAC_PAIR = re.compile(r"√[^\s\w(]|‚Ä")


def char_bytes(codec):
    out = {chr(b): b for b in range(0x80, 0x100)} if codec == "cp1252" else {}
    for b in range(0x80, 0x100):
        try:
            out[bytes([b]).decode(codec)] = b
        except UnicodeDecodeError:
            continue
    return out


def pair_pattern(codec, runs):
    table = char_bytes(codec)
    tail = "[" + "".join(re.escape(c) for c, b in table.items() if 0x80 <= b < 0xC0) + "]"
    lead = lambda lo, hi: "[" + "".join(re.escape(c) for c, b in table.items() if lo <= b < hi) + "]"
    one = f"(?:{lead(0xC2, 0xE0)}{tail}|{lead(0xE0, 0xF0)}{tail}{{2}}|{lead(0xF0, 0xF5)}{tail}{{3}})"
    return re.compile(one + (f"{{{runs},}}" if runs > 1 else ""))


PATTERNS = {f"utf8 read as {c}": pair_pattern(c, 1) for c in ONE_PAIR}
PATTERNS.update({f"utf8 read as {c}": pair_pattern(c, 3) for c in RUN_PAIRS})
PATTERNS.update({"replacement or control character": SIGNS, "html entity in text": ENTITY,
                 "cut utf8 pair": CUT_PAIR, "lost letter": LOST_LETTER, "utf8 read as mac_roman pair": MAC_PAIR})


def found(text):
    text = CLOSING.sub(" ", URL.sub(" ", text))
    return [name for name, pattern in PATTERNS.items() if pattern.search(text)]


def decode(raw):
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None
