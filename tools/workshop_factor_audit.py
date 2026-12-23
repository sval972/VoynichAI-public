"""Independent word-boundary dynamic program for factors of a finite word stock."""
from functools import lru_cache


class FactorAudit:
    def __init__(self, stock):
        self.words = frozenset(stock)
        if not self.words or "" in self.words:
            raise ValueError("Expected a finite stock of nonempty words")
        self.width = max(map(len, self.words))
        self.prefixes, self.suffixes, self.interiors = set(), set(), set()
        for word in self.words:
            for i in range(len(word) + 1):
                self.prefixes.add(word[:i])
                self.suffixes.add(word[i:])
                self.interiors.update(word[i:j] for j in range(i, len(word) + 1))

    def admits(self, text):
        # A factor either fits within one word or crosses a known word boundary.
        if text in self.interiors:
            return True
        n = len(text)
        boundary = bytearray(n + 1)
        for end in range(min(n, self.width) + 1):
            boundary[end] = text[:end] in self.suffixes
        for pos in range(n + 1):
            if not boundary[pos]:
                continue
            if n - pos <= self.width and text[pos:] in self.prefixes:
                return True
            for end in range(pos + 1, min(n, pos + self.width) + 1):
                if text[pos:end] in self.words:
                    boundary[end] = True
        return False

    def classify(self, words):
        # Scopes the memo to one line, avoiding retention of manuscript strings.
        admits = lru_cache(maxsize=None)(self.admits)
        if admits("".join(words)):
            return "intact"
        for pos in range(len(words)):
            if admits("".join(words[:pos])) and admits("".join(words[pos+1:])):
                return "one word excused"
        return "incompatible"
