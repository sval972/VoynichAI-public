"""Historical-only source sufficiency for hidden expansions on different stems."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import gzip
import json
import unicodedata as ud
from tools.abbr_direction_custody import SOURCES, fontenay, french, form, digest, dump, sample
from tools.fontenay_opportunities import clean_xml


@lru_cache(maxsize=None)
def units(s, policy):
    if policy == "nfd_lower":
        s = ud.normalize("NFD", s.lower())
    elif policy == "nfd":
        s = ud.normalize("NFD", s)
    elif policy == "lower":
        s = s.lower()
    def is_mark(c):
        return ud.category(c).startswith("M")
    grouped = []
    for c in s:
        if is_mark(c) and grouped:
            grouped[-1] += c
        else:
            grouped.append(c)
    return tuple(grouped)


def candidates(held, fulls, policy, all_expanded=False):
    spelled = defaultdict(set)
    for (g, a, b),n in fulls.items():
        a=units(a,policy)
        b=units(b,policy)
        if a==b:
            spelled[b].add(g)
    index = defaultdict(set)
    for s in ({units(b,policy) for g,a,b in fulls} if all_expanded else spelled):
        for k in (2,3,4):
            for i in range(len(s)-k+1):
                index[s[:i],s[i+k:],k].add(s)
    reasons = Counter()
    full_at = defaultdict(set)
    marked = set()
    sites = []
    for (g,a,b),n in held.items():
        a,b=units(a,policy),units(b,policy)
        if a==b:continue
        reasons['changed_occurrences']+=n
        k=len(b)-len(a)+1
        if k not in (2,3,4):continue
        possible=[i for i in range(len(a)) if a[:i]==b[:i] and a[i+1:]==b[i+k:]]
        if not possible:continue
        reasons['one_site_shape_occurrences']+=n
        if not (spelled[b]-{g}):continue
        reasons['full_attested_other_group_occurrences']+=n
        allgood=[]
        for i in possible:
            key=(a[:i],a[i+1:],k)
            options=index[key]-{b}
            if len(options)>=2:
                allgood.append((i,len(options),len([s for s in options if spelled[s]-{g}])))
                marked.add((g,a,b,i))
        if allgood:
            full_at[b].add(g)
            reasons['rival_supported_occurrences']+=n
            reasons['rival_supported_multisite_occurrences']+=n*(len(allgood)>1)
            sites.append((g,a,b,n,allgood))
    return dict(reasons=reasons,distinct_full_forms=len(full_at),different_short_full_group_sites=len(marked),
                unique_site_full_forms=len({b for g,a,b,n,good in sites if len(good)==1}),
                rival_full_outside_group=len({b for g,a,b,n,good in sites if any(v[2]>=2 for v in good)})),sites



def formula_screen(rows):
    """Fully observed two-token flanks on both sides; repeated frames flag dependence.

    Outside-group full forms and all three-way offers are counted before and after
    the frame filter. The flanks use only literal diplomatic strings. Distinct
    headers/dossiers/works remain dependent within the same edition/manuscript.
    """
    words = Counter()
    clean_words = Counter()
    incomplete = Counter()
    frames = Counter()
    contexts=[]
    for g,run in rows:
        paired=[(form(p,0), form(p,1)) for p in run]
        for j,(a,b) in enumerate(paired):
            words[g,a,b]+=1
            framing=None
            if j>=2 and j+2<len(run):
                framing=tuple(x[0] for x in paired[j-2:j]+paired[j+1:j+3])
                frames[framing]+=1
            contexts.append((g,a,b,framing))
    for g,a,b,framing in contexts:
        if framing is None:
            incomplete["missing_flanks"]+=1
        elif frames[framing]>1:
            incomplete["repeated_four_neighbor_frame"]+=1
        else:
            clean_words[g,a,b]+=1

    def supported(rows):
        summary,sites=candidates(rows, rows, "exact", False)
        surviving = [(g,a,b,n,poss) for g,a,b,n,poss in sites if any(nother>=2 for _,_,nother in poss)]
        return dict(
            distinct_admits=len(set(b for _,_,b,_,_ in surviving)),
            occurrences=sum(n for _,_,_,n,_ in surviving),
            groups=len({g for g,*_ in surviving}),
            candidate_site_count=sum(sum(nother>=2 for _,_,nother in poss)*n for g,a,b,n,poss in surviving),
            with_multiple_admitted_sites=sum(n for g,a,b,n,poss in surviving if sum(nother>=2 for _,_,nother in poss)>1),
            counts=summary)
    return dict(all_locations=len(contexts),unavailable=incomplete,
                complete_unrepeated_locations=sum(clean_words.values()),
                outside_group_handwritten_offers_all=supported(words),
                outside_group_handwritten_offers_after_filter=supported(clean_words)),words,clean_words


def annotation_inventory(path):
    root=clean_xml(path)
    bodies=list(root.iter("body"))
    tags=Counter(e.tag for b in bodies for e in b.iter())
    attr=Counter((e.tag,k) for b in bodies for e in b.iter() for k in e.attrib
                 if k.lower().rsplit("}",1)[-1] in {"lemma","stem","lemmaRef","lemmaref","root","upos","pos","morph","msd"})
    exp_ana=Counter(e.get("ana") for b in bodies for e in b.iter("expan") if e.get("ana"))
    lemma_parent=Counter(e.tag for b in bodies for e in b.iter() for c in e if c.tag=="lem")
    name_keys=Counter(e.tag for b in bodies for e in b.iter()
                      if e.tag in {"persName","placeName"} and (e.get("ref") or e.get("corresp")))
    return dict(lexical_attributes={str(k):v for k,v in attr.items()},word_elements=tags["w"],
                explicit_expansions=tags["expan"],expansion_analysis=exp_ana,
                lem_parents=lemma_parent,linked_entity_names=name_keys)


def trace_candidates(all_counts, clean_counts):
    full_origins=defaultdict(set)
    expansions=defaultdict(set)
    sites=[]
    stats=Counter()
    for g,a,b in all_counts:
        expansions[units(a,"exact")].add(units(b,"exact"))
    for g,a,b in clean_counts:
        if a==b:
            full_origins[units(b,"exact")].add(g)
    _,eligible=candidates(clean_counts,clean_counts,"exact",False)
    for g,a,b,n,positions in eligible:
        offers=[]
        other_seen_answers=expansions[a]-{b}
        for i,_,koutside in positions:
            if koutside<2:continue
            width=len(b)-len(a)+1
            opts={s for s,gs in full_origins.items() if gs-{g}
                  and len(s)==len(b) and a[:i]+s[i:i+width]+a[i+1:]==s}
            assert b in opts and len(opts)==1+koutside
            offers.append(dict(position=i,all_same_length_written_alternatives=[
                dict(units=w,source_groups=sorted(full_origins[w]-{g}),also_editorial_answer=w in expansions[a])
                for w in sorted(opts)]))
            stats["occurrences_with_another_attested_answer_inside_this_offer"]+=n*bool(other_seen_answers&opts)
        if offers:
            stats["occurrences_with_another_attested_answer_anywhere_on_roster"]+=n*bool(other_seen_answers)
            sites.append(dict(group=g,short=a,full=b,occurrences=n,all_editorial_readings=sorted(expansions[a]),
                              candidate_sites=offers))
    return sites,stats


def main():
    output = Path("results/feasibility/new_stem_expansion")
    output.mkdir(parents=True,exist_ok=True)
    answer={}
    for name,extract in [('Fontenay',fontenay),('BnF24432',french)]:
        path,expected=SOURCES[name]
        assert digest(path.read_bytes())==expected
        docs,rosters,stats=extract()
        rows=sample(docs)
        screening, counts, clean_counts=formula_screen(rows)
        # Distinguish all possible editorial full forms from actual intact spellings.
        versions={}
        for pol in ("exact","lower"):
            for use_expanded in (False,True):
                tally,_=candidates(counts,counts,pol,use_expanded)
                versions[pol+("_expanded_pool" if use_expanded else "_unchanged_pool")]=tally
        pool_ledger, ambiguity=trace_candidates(counts,clean_counts)
        private = Path("tmp/new_stem_expansion_custody")
        private.mkdir(parents=True,exist_ok=True)
        raw=gzip.compress(dump(pool_ledger),mtime=0)
        (private/(name+".json.gz")).write_bytes(raw)
        annotations=annotation_inventory(path)
        assert not annotations["lexical_attributes"]
        answer[name]=dict(source_sha256=expected,earlier_exposed_budget=sum(counts.values()),
                          groups=len({g for g,_ in rows}),parser_diagnostics=stats,
                          comparison=versions,formula_screen=screening,edition=annotations,
                          expansion_ambiguity=ambiguity,custody_ledger_sha256=digest(raw),
                          independently_annotated_stem_cases=0,
                          distinct_stem_status_unknown=screening["outside_group_handwritten_offers_after_filter"]["distinct_admits"])
    (output/"support.json").write_bytes(dump(answer))
    for coll,v in answer.items():
        print(coll,v["edition"],v["formula_screen"],v["comparison"]["exact_expanded_pool"])


if __name__=="__main__":
    main()
