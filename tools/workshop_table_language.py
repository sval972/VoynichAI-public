"""Decide whether strings occur inside arbitrary concatenations of a finite vocabulary."""


class FactorLanguage:
    """One bit per position per word, with a zero separator between successive words."""
    def __init__(self, vocabulary):
        vocabulary = sorted(set(vocabulary))
        if not vocabulary or "" in vocabulary:
            raise ValueError("Expected nonempty words")
        size = (sum(len(w)+1 for w in vocabulary)+7)//8
        starts, ends = bytearray(size), bytearray(size)
        symbols = {c:bytearray(size) for c in set("".join(vocabulary))}
        position = 0
        for word in vocabulary:
            starts[position//8] |= 1 << (position%8)
            for char in word:
                symbols[char][position//8] |= 1 << (position%8)
                position += 1
            last = position-1
            ends[last//8] |= 1 << (last%8)
            position += 1
        self.starts = int.from_bytes(starts,"little")
        self.ends = int.from_bytes(ends,"little")
        self.symbols = {c:int.from_bytes(bits,"little") for c,bits in symbols.items()}

    def longest_prefix(self, text):
        """All positions can start a factor; after an ending any word can begin."""
        if not text:
            return 0
        active = self.symbols.get(text[0],0)
        for i in range(1,len(text)):
            if not active:
                return i-1
            advance = active<<1
            if active & self.ends:
                advance |= self.starts
            active = advance & self.symbols.get(text[i],0)
        return len(text) if active else len(text)-1


def classify(words, forward, backward):
    """Test the complete factor, then excuse any one observed word with free cuts."""
    text = "".join(words)
    prefix = forward.longest_prefix(text)
    if prefix == len(text):
        return "intact"
    suffix = backward.longest_prefix(text[::-1])
    start = 0
    for word in words:
        end = start+len(word)
        if start <= prefix and len(text)-end <= suffix:
            return "one word excused"
        start = end
    return "incompatible"
