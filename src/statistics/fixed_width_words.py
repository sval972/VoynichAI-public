"""Unchanged EOS spelling and bounded complete-word recall at supplied widths."""
from random import Random
from src.statistics.stopped_extent_words import WordRows, MAX_EXTENT
from src.statistics.two_scale_reuse import Memory


def shapes(records):
    output=[]
    for record in records:
        widths=[len(word) for word in record["text"].split(" ")]
        assert widths and min(widths)>0 and sum(widths)+len(widths)-1<=MAX_EXTENT
        output.append(dict(page=record["page"],locus=record["locus"],widths=widths))
    return output


def draw(layout,prior,mixture,copying,seed,audit=False):
    weights=mixture["weights"]
    assert len(weights)==3 and weights[1]==0 and 0<=weights[2]<1
    assert abs(weights[0]+weights[2]-1)<1e-12
    rng=Random(seed)
    page=None
    texts=[]
    for shape in layout:
        if shape["page"]!=page:
            rows,cache=WordRows(prior,audit),Memory()
            page=shape["page"]
        rows.reset_context()
        words=[]
        for index,width in enumerate(shape["widths"]):
            bank=cache.word_counts(width)
            component=rng.random()
            if copying and component<weights[2] and bank:
                choices=sorted(bank)
                word=rng.choices(choices,weights=[bank[value] for value in choices],k=1)[0]
                rows.observe_word(word)
            else:
                word=rows.draw_word(width,True,rng)
            cache.observe(word,index+1<len(shape["widths"]))
            words.append(word)
        assert list(map(len,words))==shape["widths"]
        texts.append(" ".join(words))
    return texts
