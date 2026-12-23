"""Only the custody stage sees the source containers and source order."""
import json
import re
from hashlib import sha256
from random import Random
from lxml import html
import epistles
from format_rules import normalize

DOMAIN = "VoynichAI-Seneca-cycle-v1"
ARMS = ("full", "cycle", "wrong_only", "switched", "shuffled")
SIZES = [480,144,144]
SUMMARY = dict(units=124, paragraphs=2359, letters=590900, strict=[0,0,588],
               joined=[203,92,2564], barriers=[1,970,1103,93,1,1,124,0,0,0,0,2,0,0,0])


class Runs(epistles.Widths):
    """Capture only characters accepted by the frozen width transitions."""
    def __init__(self):
        super().__init__()
        self.buffer = []
        self.runs = []

    def text(self, text):
        for ch in text or "":
            before = self.chain
            super().text(ch)
            if self.chain > before:
                self.buffer.append(normalize(ch))

    def flush(self):
        if self.buffer:
            value = "".join(self.buffer)
            assert len(value) == self.chain
            self.runs.append(value)
            self.buffer.clear()

    def cut(self, reason):
        self.flush()
        super().cut(reason)

    def finish(self):
        self.flush()
        super().finish()
        assert list(map(len,self.runs)) == self.joined


def seneca(raw, expected):
    units, totals = epistles.inspect(raw, Runs)
    assert totals == expected
    pool = []
    for ordinal, unit in enumerate(units):
        for run_id, text in enumerate(unit.runs):
            if len(text) >= 768:
                pool.append(([ordinal, run_id, 0],text[:768]))
                break
    assert len(pool) == totals["joined"][1]
    return pool


def italian_body(raw):
    ordinal = iter(range(100000))
    marked = re.sub(r"<p(?=[\s>])",lambda _:f'<p data-cap="{next(ordinal)}"',raw.decode())
    main = html.fromstring(marked).xpath('//*[@id="mw-content-text"]')[0]
    for node in main.xpath('.//table|.//sup|.//style|.//script|.//aside|.//blockquote|.//ol|.//ul|.//nav|.//*[@class="pagenum"]|.//*[contains(@class,"ws-noexport")]'):
        node.drop_tree()
    rows = []
    for p in main.xpath(".//p"):
        if p.xpath('./ancestor::*[contains(@class,"reference") or contains(@class,"noprint")]'):
            continue
        if any(i.get("lang","").split("-")[0] not in ("","it") for i in p.iter()):
            continue
        s = p.text_content()
        if re.search('[«»“”„"]',s) or s.count(" ")<20:
            continue
        text = normalize(s)
        if len(text)>=96:
            rows.append((int(p.get("data-cap")),text,bool(p.xpath(".//q|.//blockquote"))))
    return rows[2:-2]


def pack(rows, slots, unique, taken):
    assert sum(len(s)//96 for _,s,_ in rows)==slots
    assert len({pos for pos,_,_ in rows}) == len(rows)
    blocked = set()
    for i in range(taken):
        rank = (2*i+1)*unique//(2*taken)
        blocked.update(range(rank,rank+slots-unique+1))
    triples, current = [], []
    offset = letters = largest = 0
    for pos, text, quote in rows:
        mask = bytearray(len(text))
        for j in range(len(text)//96):
            if offset+j in blocked:
                mask[96*j:96*j+96] = bytes([1])*96
        offset += len(text)//96
        if quote:
            continue
        for gap in re.finditer(b"\x00+", mask):
            left, right = gap.span()
            letters += right-left
            largest = max(largest, right-left)
            while left + SIZES[len(current)] <= right:
                end = left + SIZES[len(current)]
                current.append([pos,left,end])
                left = end
                if len(current) == 3:
                    triples.append(current)
                    current = []
    return triples, letters, largest


def compagni(raw, ledger):
    rows = italian_body(raw)
    triples, clear, maximum = pack(rows,416,415,8)
    assert (len(triples),clear,maximum)==(36,41911,1721)
    assert ledger["triples"]==triples and ledger["prior_windows"]==8
    assert ledger["forward_512_word_blocks"]==0 and ledger["dry_run_excluded_chapters"]==[]
    paragraphs = {p:s for p,s,_ in rows}
    pool = []
    for (p,a,b),(q,c,d),(r,e,f) in triples:
        if p==q==r and b==c and d==e:
            pool.append(([p,a,f],paragraphs[p][a:f]))
    assert len(pool)==15
    for ((p,_,end),_),((q,start,_),_) in zip(pool,pool[1:]):
        assert p<q or (p==q and end<=start)
    return pool


def select(pool):
    assert len(pool)>=12
    return [pool[(2*j+1)*len(pool)//24] for j in range(12)]


def token(label, arm, purpose):
    b = json.dumps([DOMAIN,str(label),arm,purpose],separators=(",",":")).encode()
    return sha256(b).digest()


def stream(label, arm, purpose):
    return Random(int.from_bytes(token(label,arm,purpose),"big"))


def rotate(raw):
    starts = {0,25,53,98,120}
    kept = [x for i,x in enumerate(raw) if i not in starts and i-1 not in starts]
    assert len(kept)==134
    distinct = list(dict.fromkeys(kept))
    if len(distinct)<3:
        raise ValueError("cycle unavailable")
    a,b,c = sorted(distinct,key=lambda h:-kept.count(h))[:3]
    return [{a:b,b:c,c:a}.get(h,h) for h in raw]


def construct(latin, italian):
    offers, gold = {}, {}
    for source, pool in (("L",latin),("I",italian)):
        assert len(pool)==12
        for index,(address,text) in enumerate(pool,1):
            label = source+str(index)
            assert re.fullmatch("[a-z]{768}",text)
            alphabet = list(range(26))
            stream(label,"shared","alphabet").shuffle(alphabet)
            for arm in (ARMS if source=="L" else ("outside",)):
                plain = [[ord(c)-97 for c in part] for part in (text[:480],text[480:624],text[624:])]
                permutation = list(range(26))
                if arm=="switched":
                    rng = stream(label,arm,"derangement")
                    while any(i==v for i,v in enumerate(permutation)):
                        rng.shuffle(permutation)
                if arm=="shuffled":
                    rng = stream(label,arm,"positions")
                    for part in plain:
                        rng.shuffle(part)
                blocks = [[permutation[alphabet[x]] if j else alphabet[x] for x in part]
                          for j,part in enumerate(plain)]
                if arm=="cycle":
                    blocks[2] = rotate(blocks[2])
                menu = ["F"] if arm=="wrong_only" else ["L","F"]
                stream(label,"full" if arm=="cycle" else arm,"menu").shuffle(menu)
                name = token(label,arm,"opaque").hex()
                assert name not in offers
                offers[name] = dict(menu=menu,blocks=blocks)
                gold[name] = dict(arm=arm,index=index,source=source,location=address,plain=plain,
                                  alphabet=alphabet,permutation=permutation)
    assert len(offers)==72
    return offers,gold


def produce(files):
    latin = select(seneca(files["seneca"],SUMMARY))
    italian = select(compagni(files["compagni"],json.loads(files["ledger"])["Compagni"]))
    return construct(latin,italian)

