"""Custodian-side encoding of sealed, first-pass word records. No file I/O."""
import hashlib
import hmac
import unicodedata

DISCOVERY = {"A":"men\u0304le", "B":"weible"}


def pieces(word):
    text = unicodedata.normalize("NFD", word.lower())
    while text and unicodedata.category(text[0]).startswith("P"):
        text = text[1:]
    while text and unicodedata.category(text[-1]).startswith("P"):
        text = text[:-1]
    out = []
    for c in text:
        if c.isspace():
            raise ValueError("expected one graphic token")
        if unicodedata.combining(c) and out:
            out[-1] += c
        else:
            out.append(c)
    return out


def encode(key, role, value):
    return hmac.new(key,(role + "|" + value).encode(),hashlib.sha256).hexdigest()[:32]


def view(key, pages):
    """pages maps privately shuffled page handles to all first-pass token observations."""
    assert len(key) >= 32
    def spelling(s):
        return [encode(key,"sign",c) for c in pieces(s)]
    words = {}
    for page, tokens in pages.items():
        masked = {encode(key,"token",page + "|" + str(i)): spelling(word) if word is not None else None
                  for i, word in enumerate(tokens, 1)}
        words[encode(key,"page",page)] = dict(sorted(masked.items()))
    return {"lex":{r:[spelling(w)] for r,w in DISCOVERY.items()},"words":dict(sorted(words.items()))}
