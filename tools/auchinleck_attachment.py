"""Private NLS source copies; output addresses, coverage and scores only."""
from collections import Counter
from hashlib import sha256
import html
import json
from pathlib import Path
import re

PRIVATE = Path("downloads/auchinleck_20261203")
RESULT = Path("results/preparation/20261203_auchinleck")


def column(folio, work, count=None):
    raw = (PRIVATE / (work + ".html")).read_bytes().decode("latin1")
    rows = re.findall(r'<(?:span class="mssspan"|div class="divvy50")>(.*?)</(?:span|div)>', raw, re.S)
    start = next(i for i, r in enumerate(rows) if "{f.%dra}" % folio in r)
    if count is None:
        stop = next(i for i, r in enumerate(rows[start + 1:], start + 1) if "{f.%drb}" % folio in r)
    else:
        # On 9ra three supplied verse lines (355–357) are entirely absent from
        # the photographed column. They consume no physical row.
        stop = start + count + (3 if folio == 9 else 0)
    out = []
    for offset, r in enumerate(rows[start:stop]):
        if folio == 9 and 7 <= offset <= 9:
            continue
        # HTML line numbers use an extra invisible zero. Column locators label
        # the row bearing the locator, as verified against the photographed top row.
        r = re.sub(r'^\s*\d+<font[^>]*>.*?</font>', '', r, flags=re.S)
        r = re.sub(r'<font color="red">\s*\{f\..*', '', r, flags=re.S)
        r = re.split(r'<div id="myLayer', r, maxsplit=1)[0]
        s = html.unescape(re.sub(r'<[^>]+>', '', r)).strip().lower()
        out.append((s.startswith('¶'), [t.strip('.,!?:;‘’“”"') for t in s.removeprefix('¶').split()]))
    return out


def opaque(word):
    return tuple(sha256(("auchinleck-private-discovery-v1|" + c).encode()).digest() for c in word)


def choose(vocab, initials, tails):
    # Both pools independently ordered by opaque ID; no historical row order.
    a, b = sorted(initials)
    c, d = sorted(tails)
    options = [((a, c), (b, d)), ((a, d), (b, c))]
    score = [sum((i + t) in vocab for i, t in opt) for opt in options]
    if score[0] == score[1]:
        return None, score
    return frozenset(options[score.index(max(score))]), score


def run():
    known = Counter()
    columns = {}
    for f, work in [(8, "tars"), (77, "assumpt")]:
        rows = column(f, work)
        for _, tokens in rows:
            known.update(opaque(t) for t in tokens if t.isalpha())
        columns[str(f)] = {"rows": len(rows), "first_paraph_line": next(i for i, (mark, _) in enumerate(rows, 1) if mark)}
    tests = []
    for f, work in [(9, "tars"), (78, "assumpt")]:
        rows = column(f, work, 10)
        for i in range(0, 10, 2):
            record = {"folio": f, "lines": [i + 1, i + 2]}
            words = [r[1][0] for r in rows[i:i + 2]]
            if any(len(w) < 2 or not w.isalpha() for w in words):
                record["result"] = "ineligible_form"
            elif words[0][0] == words[1][0] or words[0][1:] == words[1][1:]:
                record["result"] = "indistinguishable_swap"
            else:
                ids = list(map(opaque, words))
                heads, tails = [w[:1] for w in ids], [w[1:] for w in ids]
                answer = frozenset(zip(heads, tails))
                selected, scores = choose(known, heads, tails)
                record["unordered_scores"] = sorted(scores)
                record["result"] = "tie" if selected is None else "correct" if selected == answer else "wrong"
            tests.append(record)
    return {"discovery": columns, "pairs": tests, "outcomes": dict(Counter(t["result"] for t in tests))}


if __name__ == "__main__":
    (RESULT / "recurrence.json").write_text(json.dumps(run(), indent=2) + "\n")
