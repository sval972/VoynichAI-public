"""Count tagged sections in Stockholm's 2017 transcript without decoding them."""
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

source = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(source).hexdigest() == "79950123a2760e92f3f27287aca94d16168169651eac8a4f9c15af37e349dde3"
groups = {"opening Latin": (2, 3), "Marcus Graecus": (28, 34),
          "Cordus": (37, 42), "Libavius": (50, 54), "Longinus": (83, 83),
          "mixed Italian range": (134, 138)}
counts = {group: Counter() for group in groups}
page = None
rank = 0
for line in source.decode("utf-8-sig").splitlines():
    line = line.strip()
    if line.lower().startswith(("#page", "#pahe")) or re.fullmatch(r"#\d+[rv]", line):
        match = re.fullmatch(r"#page\s+0*(\d+)([rv])", line, flags=re.I)
        page = (int(match[1]),match[2]) if match else None
        rank = 0
        continue
    if page is None or not line or line.startswith("#"):
        continue
    rank += 1
    for group,(start,end) in groups.items():
        n,side = page
        if not start <= n <= end:
            continue
        if (group == "opening Latin" and page == (3,"v") or
            group == "Cordus" and page == (37,"r") or
            group == "Libavius" and page == (50,"r") or
            group == "Libavius" and page == (54,"v") or
            group == "mixed Italian range" and (page == (134,"r") and rank <= 2
                                              or page == (138,"v") and rank > 3)):
            continue
        counts[group]["records"] += 1
        # A conservative structural screen. Exclude any editorial markup,
        # punctuation, uncertain character or measurement symbol. At least
        # one ASCII digit is required to reduce accidental cleartext inclusion.
        if re.fullmatch(r"[abcdhikmnoqvwxy0145689M ]+",line) and re.search(r"\d",line):
            counts[group]["plain_code_records"] += 1
for group, count in counts.items():
    print(group, dict(count))
