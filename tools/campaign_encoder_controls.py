"""Same-input codebook, script and deletion contrasts on four independently identified works."""
from collections import Counter
import json
import random

from src.statistics.campaign_books import ROOT,WORKS,seed_for,source_block
from src.statistics.campaign_generators import MARKS,SCRIPT,script_line
from src.statistics.campaign_panel import summarize
from src.statistics.campaign_rivals import CoordinateCode
from tools.campaign_known_book import save


def decode_script(word):
    mapping={v:k for k,v in (SCRIPT|MARKS).items()}
    signs=sorted(mapping,key=len,reverse=True)
    output=[]
    while word:
        glyph=next((g for g in signs if word.startswith(g)),None)
        if glyph is None:
            raise ValueError("Undecodable rendered word")
        output.append(mapping[glyph])
        word=word[len(glyph):]
    return "".join(output)


def work_sample(words):
    normal,permuted=CoordinateCode(),CoordinateCode(seed_for("codebook",0))
    deletion=random.Random(2359)
    rendered={f:[] for f in ("plain","abbreviate","delete","coordinate","shuffled_code")}
    contracted=Counter()
    for word in words:
        encoded={}
        for f in ("plain","abbreviate","delete"):
            encoded[f],=script_line(word,f,deletion)
        for f,encoder in (("coordinate",normal),("shuffled_code",permuted)):
            encoded[f],=encoder.line(word)
            if encoder.decode(encoded[f])!=word:
                raise ValueError("Coordinate round-trip failure")
        if any(decode_script(encoded[f])!=word for f in ("plain","abbreviate")):
            raise ValueError("Script round-trip failure")
        if len(encoded["abbreviate"])!=len(encoded["delete"]):
            raise ValueError("Unmatched deletion width")
        if encoded["plain"]!=encoded["abbreviate"]:
            contracted[word[-2:]]+=1
        for f,s in encoded.items():
            rendered[f].append(s)
    results={}
    for f,text in rendered.items():
        lines=[(i//256,text[i:i+8]) for i in range(0,len(text),8)]
        table=summarize(lines)
        collisions=len(set(words))-len(set(text))
        results[f]=dict(distinct=len(set(text)),normalized_type_collisions=collisions,
                        h1=table["statistics"][1],h2=table["statistics"][2],tandem=table["statistics"][15],
                        within_line_exact=table["statistics"][7],first_8=text[:8])
    return dict(tokens=len(words),contracted=dict(contracted),changed_fraction=contracted.total()/len(words),
                measures=results)


if __name__=="__main__":
    rows={}
    for name in WORKS:
        # Disjoint reference third; do not sample a challenge or its truth key.
        words=source_block(name,"reference")[:2048]
        rows[name]=work_sample(words)
        print(name,rows[name]["tokens"],rows[name]["contracted"])
    save(ROOT/"results/E2359/paired_encoder_controls.json",rows)
