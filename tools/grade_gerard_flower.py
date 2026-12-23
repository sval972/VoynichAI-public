"""Rejoin the frozen anonymous observations to their verified historical pages."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tools.flower_keyword_scoring import checks, comparison
from tools.gerard_flower_panel import FLOWER, roster
from tools.gerard_paired_plate_intake import candidates
from tools.herbal_control_opportunity import BASE

OUT = Path("results/E2377")
# After the blind record was committed, all full pages were compared with the
# TEI captions and with their original picture rectangles. No card is upgraded.
BAD_REGION = {4, 5, 6, 8, 13}
PARTIAL_OR_MULTIPART = {10, 14, 23, 24}


def grade():
    pairs, metadata = roster()
    order = json.loads((OUT/"order.json").read_bytes())
    frozen = json.loads((OUT/"gerard_visual_observations.json").read_bytes())["observations"]
    sources = json.loads((OUT/"sources.json").read_bytes())
    pages = {r["printed"]: r for r in candidates(include_passages=True)}
    if len(set(order)) != 24 or [r["card"] for r in frozen] != list(range(1,25)):
        raise ValueError("Frozen cards changed")
    enrolled = [page for pair in pairs for page in pair]
    if len(set(enrolled)) != 24 or {metadata[p]["leaf"] for p in enrolled} != set(order):
        raise ValueError("Selected printed pages changed")
    cards, observations = {}, {}
    for page in enrolled:
        leaf = metadata[page]["leaf"]
        i = order.index(leaf) + 1
        original = BASE/f"gerard_flower_n{leaf}.jpg"
        card = BASE/"E2377_cards"/f"{i:02}.png"
        for path, key in [(original,"sha256"),(card,"card_sha256")]:
            if sha256(path.read_bytes()).hexdigest() != sources[str(leaf)][key]:
                raise ValueError("Original or masked card changed")
        owner = ("figure outside or cut by wrong rectangle" if i in BAD_REGION else
                 "partial or multipart woodcut" if i in PARTIAL_OR_MULTIPART else
                 "printed page and caption matched to this woodcut")
        rating = "U" if i in BAD_REGION | PARTIAL_OR_MULTIPART else frozen[i-1]["rating"]
        observations[page] = rating
        cards[i] = dict(printed=page, scan=leaf, caption=pages[page]["figure"],
                        owner=owner, original=frozen[i-1]["rating"], final=rating)
    if len({v["sha256"] for v in sources.values()}) != 24:
        raise ValueError("Repeated scan")
    rows, detail = [], []
    for a,b in pairs:
        x,y = pages[a],pages[b]
        def mention(row, field):
            return bool(FLOWER.intersection(row[field][:44]))
        if x["book"] != y["book"] or mention(x,"remedy_words") != mention(y,"remedy_words"):
            raise ValueError("Wrong matched groups")
        if not mention(x,"description_words") or mention(y,"description_words"):
            raise ValueError("Wrong direction")
        ratings = observations[a],observations[b]
        rows.append((str(a),x["book"],None,*ratings))
        detail.append(dict(positive=a,negative=b,book=x["book"],remedy=mention(x,"remedy_words"),
                           ratings=ratings, score=comparison(*ratings)))
    result=checks(rows,"known")
    del result["by_quire"]
    result.update(cards=cards,pairs=detail,card_counts=dict(Counter(observations.values())))
    return result


if __name__=="__main__":
    data=grade()
    (OUT/"historical_score.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print({k:v for k,v in data.items() if k not in {"cards","pairs"}})
