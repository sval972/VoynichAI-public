"""Historical A1 custody and scoring. No manuscript loader or native geometry."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean

from tools.phase1_slot_law import WordLaws, fingerprint, model_edges


BASE = Path("results/preparation/phase1")
FAMILIES = ("naibbe", "timm", "plain", "abbreviate", "delete")
N = 1536
WARM = 512


def write_once(path, value):
    data = (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))+"\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Prior bytes differ: {path}")
    else:
        if BASE.is_dir() and path.is_relative_to(BASE):
            used = sum(p.stat().st_size for p in BASE.rglob("*") if p.is_file())
            if used+len(data)>31*1024**2:
                raise ValueError("historical output cap; preserve partial pass")
        path.write_bytes(data)
    return sha256(data).hexdigest()


def capped(lines, n):
    rows = []
    for row in lines:
        part = row[:n]
        if part:
            rows.append(part)
            n -= len(part)
        if n == 0:
            return rows
    raise ValueError("Insufficient words")


def source_lines(family, work, index):
    from src.statistics.campaign_books import plaintext, seed_for
    from src.statistics.campaign_generators import Naibbe, script_line
    key = seed_for("phase1-a1-v1", work, family)
    if family == "timm":
        import gzip
        # Four different books and pseudorandom seeds, single initializer and lineage.
        folder = Path("results/E2359/calibration_v1/reference") / ("timm_"+str(index))
        path = folder / "known_book.json.gz"
        record = json.loads((folder/"generation.json").read_bytes())
        if sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError("Timm archive mismatch")
        for _, _, words in json.loads(gzip.decompress(path.read_bytes())):
            yield words
        return
    words = plaintext(work)
    start = len(words)//2
    rng = Random(key)
    encoder = Naibbe(key) if family == "naibbe" else None
    for i in range(start, len(words)-7, 8):
        line = " ".join(words[i:i+8])
        yield encoder.line(line) if encoder else script_line(line, family, rng)


def private_ranks(lines, seed, shared=False):
    # Deliberately independent permutation per book. The warmup supplies only
    # within-book sign ranks. Tied signs use first physical occurrence.
    symbols = dict.fromkeys(x for row in lines for w in row for x in w)
    if shared:
        # Invertible on the whole BMP (all printed generator units are in it).
        rng = Random(seed)
        odd, offset = 2*rng.randrange(32768)+1, rng.randrange(65536)
        if any(ord(c)>=65536 for c in symbols):
            raise ValueError("Unit outside the frozen challenge alphabet")
        key = {c:(odd*ord(c)+offset)%65536 for c in symbols}
    else:
        perm = Random(seed).sample(range(65536), len(symbols))
        key = dict(zip(symbols, perm))
    rows = [[tuple(key[c] for c in w) for w in row] for row in lines]
    warm = capped(rows, WARM)
    counts = Counter(c for row in warm for w in row for c in w)
    ranks = {c:i for i,c in enumerate(sorted(counts, key=counts.get, reverse=True))}
    out = []
    skip = WARM
    for row in rows:
        keep = row[min(len(row), skip):]
        skip = max(0, skip-len(row))
        if keep:
            out.append(keep if shared else [tuple(ranks.setdefault(c, len(ranks)) for c in w) for w in keep])
    return out


def custody():
    from src.statistics.campaign_books import WORKS, seed_for
    index = {}
    for wi, work in enumerate(WORKS):
        for family in FAMILIES:
            lines = capped(source_lines(family, work, wi), WARM + N)
            one, two = [private_ranks(lines, seed_for("a1-rank", work, family, i)) for i in (1,2)]
            if one != two:
                raise ValueError("Bookwise alphabet permutation changed a model input")
            handle = sha256(f"phase1|opaque|{work}|{family}".encode()).hexdigest()[:20]
            digest = write_once(BASE / "a1_private" / (handle+".json"), dict(
                ranks=one, **{v:private_ranks(lines, seed_for("a1-global",v), shared=True)
                              for v in ("primary","renamed")}))
            index[work, family] = (handle, digest)
    tasks = []
    grades = []
    for fold in range(4):
        roles = [WORKS[(fold+i)%4] for i in range(4)]
        for held in FAMILIES:
            query = index[roles[3],held][0]
            for drop in (None, *FAMILIES):
                bank = [f for f in FAMILIES if f != drop]
                handles = [sha256(f"{fold}/{f}/a1".encode()).hexdigest()[:12] for f in bank]
                assignment = dict(zip(handles, bank))
                rows = {h:[index[w,f][0] for w in roles[:3]] for h,f in assignment.items()}
                case = sha256(f"{query}/{drop}".encode()).hexdigest()[:20]
                tasks.append(dict(id=case, query=query, bank=rows))
                grades.append(dict(id=case, held=held, drop=drop, book=roles[3], families=assignment))
    write_once(BASE/"a1_private/tasks.json", sorted(tasks,key=lambda r:r["id"]))
    write_once(BASE/"a1_custody/grades.json", grades)
    write_once(BASE/"a1_custody/sources.json", {f"{w}/{f}":v for (w,f),v in index.items()})


METHODS = ("slot_gain", "char", "edges")


def separation(ref, obs, expected, method):
    """Deviation from held-work reference and, separately, predicted edge rates."""
    if not min(ref["edges"], obs["edges"]):
        return None
    scales = {"repeats": .005, "edits": .02}
    terms = [abs(ref[k]/ref["edges"] - obs[k]/obs["edges"])/s for k,s in scales.items()]
    if method == "edges":
        return mean(terms)
    if not ref["novel"] or not obs["novel"]:
        return None
    if method == "slot_gain":
        names = ("gain", "novel_gain")
        law = expected["slot"]
    elif method == "char":
        names = ("char_loss", "novel_char")
        law = expected["char"]
    else:
        raise ValueError(method)
    terms.extend(abs(ref[k]-obs[k])/.25 for k in names)
    terms.extend(abs(obs[k]/obs["edges"]-law[k]/law["draws"])/s for k,s in scales.items())
    return mean(terms)


def classify(options):
    if not options or any(item["distance"] is None or item["limit"] is None
                          for item in options.values()):
        return None
    order = sorted((v["distance"],k) for k,v in options.items())
    best, label = order[0]
    if best > options[label]["limit"] or (len(order)>1 and order[1][0]-best <= .25):
        return None
    return label


def canonical(rows, vocabulary):
    labels = vocabulary.copy()
    output = [[tuple(labels.setdefault(c,len(labels)) for c in w) for w in line] for line in rows]
    return output, labels


def score(view):
    files = BASE / "a1_private"
    tasks = json.loads((files/"tasks.json").read_bytes())
    panels, outputs, models = {}, {}, {}
    def rows(h):
        if h not in panels:
            raw = json.loads((files/(h+".json")).read_bytes())
            panels[h] = [[tuple(w) for w in line] for line in raw[view]]
        return panels[h]
    for task in tasks:
        bank = task["bank"]
        # Each candidate law is trained on a fixed work. Its own reference,
        # calibration and query panels are disjoint source works in this fold.
        options = {}
        for label, (fit, ref, band) in bank.items():
            if fit not in models:
                train, vocabulary = canonical(rows(fit), {})
                law = WordLaws([w for line in train for w in line])
                models[fit] = law, vocabulary, model_edges(law), {}
            law, vocabulary, expected, cache = models[fit]
            for h in (ref, band, task["query"]):
                if h not in cache:
                    observed, _ = canonical(rows(h), vocabulary)
                    cache[h] = fingerprint(law, observed)
            measures = {}
            for method in METHODS:
                band_distance = separation(cache[ref], cache[band], expected, method)
                measures[method] = dict(distance=separation(cache[ref], cache[task["query"]], expected, method),
                                        limit=None if band_distance is None else band_distance+.25)
            options[label] = dict(measures=measures, held=cache[task["query"]], generated=expected,
                                  reference=cache[ref], calibration=cache[band])
        calls = {m:classify({k:v["measures"][m] for k,v in options.items()}) for m in METHODS}
        outputs[task["id"]] = dict(calls=calls, options=options)
    print("calls digest", write_once(BASE/("a1_calls_"+view+".json"),outputs))


