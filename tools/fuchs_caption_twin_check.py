"""Synthetic-only check of a stateless, opaque caption-pair interface. No source I/O."""
from collections import Counter
import hashlib
import hmac

CATEGORIES = ("A", "B")


def read_pair(lexicon, captions):
    """Return local word IDs. Unknown surface forms cannot establish an absence."""
    matches = {}
    for category in CATEGORIES:
        hits = [(caption_id, word_id) for caption_id, words in captions.items()
                for word_id, spelling in words.items() if tuple(spelling) in lexicon[category]]
        if len(hits) != 1:
            return None
        matches[category] = hits[0]
    if matches["A"][0] == matches["B"][0]:
        return None
    return {category: location[1] for category, location in matches.items()}


def fixture(key, swap=False, identical=False, absent=False, unfamiliar=False):
    # These invented words are never shown to the reader. Each local ID and sign
    # alphabet is independently redrawn for each whole session (discovery + query).
    def handle(role, x):
        return hmac.digest(key,(role+"|"+x).encode(),"sha256")[:12].hex()
    def spell(s):
        return tuple(handle("unit",x) for x in s)
    lexicon = {"A":{spell("uv"),spell("u~")},"B":{spell("pq")}}
    forms = ["u~","pq"]
    if swap:forms.reverse()
    if identical:forms=["uv","uv"]
    if absent: forms[1]=""
    if unfamiliar:forms[1]="p!"
    records=[]
    answer={}
    for i,form in enumerate(forms):
        cid=handle("caption",str(i))
        words=[(handle("word",str(i)+"0"),spell("zz"))]
        if form:
            term=handle("word",str(i)+"1")
            words.append((term,spell(form)))
            if form in ("uv","u~"): answer["A"]=term
            elif form=="pq":answer["B"]=term
        records.append((cid,dict(sorted(words))))
    return lexicon,dict(sorted(records)),answer


def check():
    for n in range(40):
        key=hashlib.sha256(f"synthetic-twin-{n}".encode()).digest()
        for swap in (False,True):
            lex,pair,truth=fixture(key,swap=swap)
            assert read_pair(lex,pair)==truth
            words = [sp for caption in pair.values() for sp in caption.values()]
            pooled = Counter(words)
            profiles = [sorted((len(sp), pooled[sp]) for sp in caption.values()) for caption in pair.values()]
            assert profiles[0] == profiles[1]
            left, right = pair.values()
            assert len(set(left.values()) & set(right.values())) == 1
            assert all(word_id not in truth.values() for caption in pair.values()
                       for word_id,sp in caption.items() if pooled[sp] == 2)
            rev={c:dict(reversed(list(w.items()))) for c,w in reversed(list(pair.items()))}
            assert read_pair(lex,rev)==truth
        for kwargs in (dict(identical=True),dict(absent=True),dict(unfamiliar=True)):
            lex,pair,_=fixture(key,**kwargs)
            assert read_pair(lex,pair) is None
    print("40 independently renamed synthetic twins: both orientations and input orders preserved, all 120 unsupported pairs abstained.")

if __name__=="__main__":check()
