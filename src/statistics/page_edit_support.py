"""Whole-page occurrence-excluded exact or one-codepoint edit support."""
from collections import Counter,defaultdict

class WordSupportIndex:
    """Index a fixed donor stock once and query occurrence-excluded support."""

    def __init__(self, words):
        self.frequency = Counter(words)
        self.longer = defaultdict(list)
        self.substitution = defaultdict(list)
        for word in self.frequency:
            for j in range(len(word)):
                self.longer[word[:j] + word[j+1:]].append(word)
                self.substitution[len(word), j, word[:j], word[j+1:]].append(word)

    def donor(self, word, exclude_one=False):
        own_available = self.frequency[word] > int(exclude_one)
        candidates = {word} if own_available else set()
        candidates.update(self.longer.get(word, ()))
        for j in range(len(word)):
            shorter=word[:j]+word[j+1:]
            if shorter and shorter in self.frequency:
                candidates.add(shorter)
            candidates.update(self.substitution.get((len(word),j,word[:j],word[j+1:]), ()))
        if not own_available:
            candidates.discard(word)
        return min(candidates) if candidates else None


def indexed_support(words):
    index = WordSupportIndex(words)
    return {word:index.donor(word, True) for word in sorted(index.frequency)}

def edit_distance(a,b):
    row=list(range(len(b)+1))
    for j,x in enumerate(a,1):
        following=[j]
        for k,y in enumerate(b,1):
            following.append(min(following[-1]+1,row[k]+1,row[k-1]+(x!=y)))
        row=following
    return row[-1]

def audited_support(words):
    frequency=Counter(words)
    return {word:next((other for other in sorted(frequency)
        if (other!=word or n>1) and abs(len(word)-len(other))<=1 and edit_distance(word,other)<=1),None)
        for word,n in sorted(frequency.items())}
