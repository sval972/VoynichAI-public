"""Build the historical lexical challenge without using any woodcut pixels."""
from collections import Counter,defaultdict
from functools import lru_cache
from tools.gerard_paired_plate_intake import candidates
from tools.gerard_woodcut_layout import REFERENCE,index_layout

FLOWER={"floure","floures","flour","flours","flower","flowers"}


def rank_pairs(positive,negative):
    """Maximize ordered matches and then minimize total printed-page distance."""
    positive=sorted(positive)
    negative=sorted(negative)
    @lru_cache(None)
    def best(i,j):
        if i==len(positive) or j==len(negative):
            return 0,0,()
        a,b=positive[i],negative[j]
        n,cost,tail=best(i+1,j+1)
        return max((n+1,cost-abs(a-b),((a,b),)+tail),best(i+1,j),best(i,j+1))
    return best(0,0)[2]


def roster():
    boxes=dict(index_layout())
    groups=defaultdict(lambda:defaultdict(list))
    records={}
    for row in candidates(include_passages=True):
        leaf=row["leaf"]
        if leaf in REFERENCE:continue
        large=[b for b in boxes[leaf] if b[2]-b[0]>=0.15 and b[3]-b[1]>=0.16
               and (b[2]-b[0])*(b[3]-b[1])>=0.04]
        if len(large)!=1:continue
        mentions=bool(FLOWER.intersection(row["description_words"][:44]))
        remedy=bool(FLOWER.intersection(row["remedy_words"][:44]))
        groups[row["book"],remedy][mentions].append(row["printed"])
        records[row["printed"]]=dict(leaf=leaf,box=large[0],printed=row["printed"],figure=row["figure"])
    pairs=[]
    for region,d in sorted(groups.items()):
        pairs+=list(rank_pairs(d[True],d[False]))
    return pairs,records


if __name__=="__main__":
    pairs,records=roster()
    print("matched historical pairs",len(pairs),"unique leaves",len({records[p]["leaf"] for pair in pairs for p in pair}))
    print("printed-page distance bins",Counter(abs(a-b)//50 for a,b in pairs))
