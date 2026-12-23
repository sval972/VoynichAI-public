"""Post-release historical source custody for the fixed E2385 overlap diagnosis."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import json
import argparse
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import historical_word_custody as source
import historical_word_seal as sealed


OUT = Path("results/feasibility/fit_overlap_20261130")


@dataclass
class Block:
    name: str
    q: str
    r: str
    foils: tuple
    words: dict
    ids: dict
    token: str
    fit: set
    held: set


def original():
    sealed.require_custodian()
    manifest=source.load(sealed.REAL/"manifest.json")
    seed=sealed.seed_record(sealed.REAL/"enrollment.dpapi",manifest["binding"],False)
    universe=source.candidate_universe()
    mask_bytes,key_bytes=sealed.build(seed,universe)
    if sealed.checksum(mask_bytes)!=manifest["masked_sha256"] or sealed.checksum(key_bytes)!=manifest["grade_key_sha256"]:
        raise ValueError("Original enrollment did not reproduce")
    mask,key=json.loads(mask_bytes),json.loads(key_bytes)
    words,groups,pairs=universe
    i,j=sealed.order(seed,pairs,"pair-of-collections")[0]
    blocks=[]
    for n,(names,_,_) in enumerate([groups[0][i],groups[1][j]]):
        p=sealed.keyed(seed,"panel",n)[:32]
        role=key[p]["roles"]
        q,r=sealed.order(seed,names[:2],"query-order",n)
        foils=sealed.order(seed,names[2:],"foil-order",n)
        vocabulary={sealed.keyed(seed,"word",role["query"],c)[:32]:c for l,c in words[n] if l==q}
        fit,held=[{vocabulary[z] for z in mask[p]["lists"][role["query"]][phase]} for phase in ("fit","held")]
        assert len(fit)==11 and len(held)==7 and not fit & held
        blocks.append(Block(key[p]["block"],q,r,foils,words[n],role,p,fit,held))
    return seed,mask,blocks


def roots(entry):
    return frozenset({("primary-expert",entry.cognate)} | set(entry.roots))


def word_roots(b,langs,concepts):
    return set().union(*(roots(b.words[l,c]) for l in langs for c in concepts if (l,c) in b.words))


def candidates(b,other):
    """Keep the original roots protected; new meanings must occur cleanly in both actual varieties."""
    _,old,_=source.exposure()
    blocked_roots = word_roots(b,(b.q,b.r,*b.foils),b.held)
    held_words = {l:{b.words[l,c].signs for c in b.held} for l in (b.q,b.r)}
    old_fit = word_roots(b,(b.q,b.r),b.fit)
    common=({c for l,c in b.words if l==b.q} & {c for l,c in b.words if l==b.r})
    common -= old | b.held | other.held | other.fit
    good = {}
    for c in common:
        q,r=b.words[b.q,c],b.words[b.r,c]
        match=q.cognate==r.cognate
        if b.name=="Kessler" and ((b.r in q.probable)!=match or (b.q in r.probable)!=match):
            continue
        project_roots=roots(q)|roots(r)
        if (project_roots & blocked_roots or (c not in b.fit and project_roots & old_fit)
                or q.signs in held_words[b.q] or r.signs in held_words[b.r]):
            continue
        good[c]=project_roots
    # Protect the fixed historical training set, then drop ambiguous cross-meaning links among
    # additional terms. A candidate's source-root membership may never change with row order.
    by_root=defaultdict(set)
    for c,links in good.items():
        for link in links:
            by_root[link].add(c)
    cross={c for terms in by_root.values() if len(terms)>1 for c in terms}
    clean=set(good)-cross
    if not b.fit<=clean:
        raise ValueError("Original integrity check failed; alternative source restrictions hit the original fit")
    return clean


def inventory(b,other):
    pool=candidates(b,other)
    fresh=pool-b.fit
    linked={c for c in pool if b.words[b.q,c].cognate==b.words[b.r,c].cognate}
    held_linked={c for c in b.held if b.words[b.q,c].cognate==b.words[b.r,c].cognate}
    assert len(held_linked)==5
    # The Kessler primary classes define word truth. Extra IE-CoR root links across possible
    # same-meaning synonyms are excluded from an "uncorrelated" control as well.
    qfit=word_roots(b,(b.q,),b.fit)
    possible_relative={c for c in pool if roots(b.words[b.r,c]) & qfit}
    fixed_unlinked=pool-possible_relative
    matches_fixed={c for c in pool if b.words[b.r,c].cognate in {b.words[b.q,x].cognate for x in b.fit}}
    raw=source.rows((source.SEA if b.name=="SEABOR" else source.KES)/"cldf/forms.csv")
    ids=source.params(source.SEA if b.name=="SEABOR" else source.KES)
    raw_options=sum(1 for record in raw if record["Language_ID"]==b.r and ids[record["Parameter_ID"]] in b.fit)
    # With one common candidate set of 11, an entirely disjoint relative fitting list can
    # be filled from remaining meanings, independently of which prospective 11 get selected.
    high=min(11,len(linked & fresh))
    shifted_possible=(len(fresh)>=11 and len(pool)-11>=11)
    # Direct historical absence over every held row, not only over corresponding concept.
    absent=[c for c in b.held if b.words[b.q,c].cognate not in {b.words[b.r,x].cognate for x in b.held}]
    return dict(held_size=7,original_fit=11,held_counterparts=len(held_linked),absent_from_all_held_rows=len(absent),
                original_linked_fit=len(linked&b.fit),raw_relative_rows_for_original_eleven_meanings=raw_options,
                eligible_synonym_replacements_within_original_meanings=0,
                eligible_shared_concepts_in_pair_including_original_fit=len(pool),
                eligible_unused_shared_meanings=len(fresh),unused_linked_meanings=len(fresh&linked),
                unused_different_class_meanings=len(fresh-linked),
                fixed_query_linked_relative_choices=len(matches_fixed),
                fixed_query_relative_choices_outside_every_query_root=len(fixed_unlinked),
                fixed_query_attainable_overlap_range=[max(0,11-len(fixed_unlinked)),min(11,len(matches_fixed))],
                fixed_query_fresh_relative_pool_minmax_length=_lengths(b,b.r,fresh),
                new_common_query_from_unused_meanings=len(fresh)>=11,
                new_common_query_possible_maximum_overlap=high if len(fresh)>=11 else None,
                new_common_query_minimum_without_any_shared_roots=0 if shifted_possible else None,
                possible_disjoint_11_with_entirely_unused_relative_terms=(len(fresh)>=22),
                prospective_new_fit_query_lengths=_lengths(b,b.q,fresh),
                prospective_new_fit_relative_lengths=_lengths(b,b.r,fresh),
                original_fit_query_lengths=_lengths(b,b.q,b.fit),original_fit_relative_lengths=_lengths(b,b.r,b.fit))


def _lengths(b,l,cs):
    sizes=sorted(len(b.words[l,c].signs) for c in cs)
    return [min(sizes),max(sizes)] if sizes else []


def pilot_concepts_by_phase():
    by_phase=defaultdict(set)
    for name in ("fullform_20261130","seabor_custody"):
        blind=source.load(source.BASE/name/"masked.json")
        key=source.load(source.BASE/name/"key.json")
        for p,payload in blind.items():
            if name=="seabor_custody":
                concepts=set(source.params(source.SEA).values())
                lookup={source.digest("word",p,l,c)[:24]:c for l in key[p]["languages"].values() for c in concepts}
            else:
                lookup={h:v[0] for h,v in key[p]["words"].items()}
            for phases in payload["lists"].values():
                for phase,words in phases.items():
                    by_phase[phase].update(lookup[h] for h in words)
    return by_phase


def qualifications(sea,k):
    raw_cl={x["Form_ID"]:x["Cognateset_ID"] for x in source.rows(source.KES/"cldf/cognates.csv")}
    par=source.params(source.KES)
    cl={(r["Language_ID"],par[r["Parameter_ID"]]):raw_cl[r["ID"]]
        for r in source.rows(source.KES/"cldf/forms.csv")}
    raw={c for l,c in cl if l==k.q and cl[k.q,c]==cl[k.r,c]}
    kw=source.kessler()
    vetted={c for c in raw if (k.q,c) in kw and (k.r,c) in kw
            and k.r in kw[k.q,c].probable and k.q in kw[k.r,c].probable}
    qualified={c for c in vetted if (k.q,c) in k.words and (k.r,c) in k.words}
    by_phase=pilot_concepts_by_phase()
    prev_scored=by_phase["held"]|by_phase["dev"]
    prev_fit=by_phase["fit"]-prev_scored
    assert prev_scored|prev_fit==source.exposure()[1]
    remaining=qualified-k.held-prev_scored-prev_fit
    pool=candidates(sea,k)
    novel=pool-sea.fit
    positive={c for c in novel if sea.words[sea.q,c].cognate==sea.words[sea.r,c].cognate}
    by_len=lambda cs:dict(sorted(Counter(len(sea.words[sea.r,c].signs) for c in cs).items()))
    held_types=set(t for c in sea.held for t in sea.words[sea.r,c].signs)
    signs=lambda cs:{t for c in cs for t in sea.words[sea.r,c].signs}
    return {"Kessler":{"all_equal_expert_classes":len(raw),"strict_known_cognate_meanings":len(vetted),
            "ie_crosswalk_remaining":len(qualified),"these_in_current_kessler_held":len(qualified & k.held),
            "these_in_previous_fit_only":len(qualified & prev_fit),"these_in_previous_scored":len(qualified & prev_scored),
            "remaining_in_seabor_fit":len(remaining & sea.fit),"remaining_in_seabor_held":len(remaining & sea.held),
            "remaining_with_full_exposure_exclusion":len(remaining-sea.fit-sea.held)},
            "SEABOR":{"relative_original_length_counts":by_len(sea.fit),
            "relative_unused_linked_lengths":by_len(positive),"relative_unused_nonlinked_lengths":by_len(novel-positive),
            "common_unused_fillers_outside_all_original_and_four_new_query_terms":len(positive),
            "held_relative_sign_types":len(held_types),
            "covered_by_original_relative_fit":len(held_types & signs(sea.fit)),
            "covered_somewhere_in_unused_relative_pool":len(held_types & signs(novel)),
            "covered_somewhere_in_common_unused_filler_pool":len(held_types & signs(positive)),
            "covered_by_four_nonlinked_terms":len(held_types & signs(novel-positive)),
            "held_sign_types_in_original_fit_missing_from_entire_unused_relative_pool":
                len((held_types & signs(sea.fit))-signs(novel))}}


SALT = "voynichai-fit-overlap-development-20261130-v1"
INPUTS = Path("tmp/fit_overlap_20261130/inputs")


def rankcode(purpose,concepts):
    return sha256(sealed.serialize([SALT,purpose,sorted(concepts)])).hexdigest()


def counts(b,lang,meanings):
    return Counter(s for c in meanings for s in b.words[lang,c].signs)


def length_counts(b,lang,meanings):
    return Counter(len(b.words[lang,c].signs) for c in meanings)


def distance(a,b):
    return sum(abs(a[k]-b[k]) for k in a.keys()|b.keys())


def discrepancy(a,b,hold):
    mismatched={t for t in hold if (a[t]>0)!=(b[t]>0)}
    return len(mismatched),sum(hold[t] for t in mismatched)


def close_set(b,purpose,options,target,held):
    def quality(cs):
        profile=counts(b,b.r,cs)
        return (*discrepancy(profile,target,held),distance(profile,target),rankcode(purpose,cs))
    return min(options,key=quality)


def greedy_length_matched(b,eligible,held):
    target=counts(b,b.r,b.fit)
    quota=length_counts(b,b.r,b.fit)
    current=frozenset()
    while len(current)<11:
        have=length_counts(b,b.r,current)
        choices=[current|{x} for x in eligible-current if have[len(b.words[b.r,x].signs)]<quota[len(b.words[b.r,x].signs)]]
        current=close_set(b,"a-relative",choices,target,held)
    while True:
        neighbors=[current]
        for out in current:
            neighbors.extend((current-{out})|{new} for new in eligible-current
                              if len(b.words[b.r,out].signs)==len(b.words[b.r,new].signs))
        best=close_set(b,"a-relative",neighbors,target,held)
        if best==current:
            return set(best)
        current=best


def design(b,other):
    valid=candidates(b,other)
    outside=valid-b.fit
    linked={c for c in outside if b.words[b.q,c].cognate==b.words[b.r,c].cognate}
    null=outside-linked
    assert len(linked)==30 and len(null)==4
    hold=counts(b,b.r,b.held)
    a_low=greedy_length_matched(b,outside,hold)
    assert length_counts(b,b.r,a_low)==length_counts(b,b.r,b.fit)
    choices=[set(x) for x in combinations(sorted(c for c in b.fit if len(b.words[b.r,c].signs)==4),4)]
    focal=close_set(b,"mixed-focal",choices,counts(b,b.r,null),hold)
    retained=sorted(b.fit-focal,key=lambda c:rankcode("retain-three",[c]))[:3]
    query=focal|set(retained)|null
    result={"a_high":(b.fit,b.fit),"a_low":(b.fit,a_low)}
    ordered=sorted(linked,key=lambda c:rankcode("filler-pool",[c]))
    baseline_lengths=length_counts(b,b.r,b.fit)
    for i in range(3):
        pool=ordered[i::3]
        assert len(pool)==10
        def quality(combination):
            fillers=set(combination)
            h,l=counts(b,b.r,focal|fillers),counts(b,b.r,null|fillers)
            return (*discrepancy(h,l,hold),distance(length_counts(b,b.r,focal|fillers),baseline_lengths),
                    distance(h,l),rankcode("fillers-"+str(i+1),fillers))
        fillers=set(min(combinations(pool,7),key=quality))
        assert not fillers & query
        result["b"+str(i+1)+"_high"]=(query,focal|fillers)
        result["b"+str(i+1)+"_low"]=(query,null|fillers)
    return result


def replace_fit(seed,b,data,role,meanings):
    lang=b.r if role=="relative" else b.q
    ls=b.ids[role]
    original={c:list(b.words[lang,c].signs) for c in meanings}
    rendered=sealed.change_columns(seed,b.token,"fit",original) if role=="broken" else original
    data["lists"][ls]["fit"]={sealed.keyed(seed,"word",ls,c)[:32]:
        [sealed.keyed(seed,"sign",ls,s)[:32] for s in form] for c,form in rendered.items()}
    if role=="broken":
        # Check the source-to-rendered relation jointly in both phases using the same opaque output alphabet.
        outputs=defaultdict(set)
        for phase,cs,real in (("fit",meanings,original),("held",b.held,{c:b.words[b.q,c].signs for c in b.held})):
            for c in cs:
                response=data["lists"][ls][phase][sealed.keyed(seed,"word",ls,c)[:32]]
                for a,x in zip(real[c],response,strict=True):
                    outputs[a].add(x)
        if not any(len(opts)>1 for opts in outputs.values()):
            raise ValueError("Changed control has a consistent mapping; stop")



def emit():
    sealed.committed_bytes(Path(__file__))
    sealed.committed_bytes(OUT/"CONSTRUCTION.md")
    seed,mask,(b,other)=original()
    conditions=design(b,other)
    INPUTS.mkdir(parents=True,exist_ok=True)
    manifest={}
    for stem,(query,relative) in conditions.items():
        data=deepcopy(mask[b.token])
        if query!=b.fit:
            for role in ("query","copy","broken"):
                replace_fit(seed,b,data,role,query)
        if relative!=b.fit:
            replace_fit(seed,b,data,"relative",relative)
        for role,ls in b.ids.items():
            assert data["lists"][ls]["held"]==mask[b.token]["lists"][ls]["held"]
            if role.startswith("foil"): assert data["lists"][ls]==mask[b.token]["lists"][ls]
        if stem=="a_high": assert data==mask[b.token]
        raw=sealed.serialize({b.token:data})
        sealed.write_once(INPUTS/(stem+".json"),raw)
        comparisons={"query_foil_1":len(query & b.fit),"query_foil_2":len(query & b.fit),
                     "relative_foil_1":len(relative & b.fit),"relative_foil_2":len(relative & b.fit),
                     "query_relative":len(query & relative)}
        cognate_roots={b.words[b.q,c].cognate for c in query}
        participating={c for c in relative if b.words[b.r,c].cognate in cognate_roots}
        stem_other=stem.rsplit("_",1)[0]+("_high" if stem.endswith("low") else "_low")
        alt_relative=conditions[stem_other][1]
        focus=counts(b,b.r,relative)
        alternate=counts(b,b.r,alt_relative)
        hold=counts(b,b.r,b.held)
        per_sign={sealed.keyed(seed,"sign",b.ids["relative"],s)[:32]:{
            "held_tokens":v,"fit_tokens":focus[s],"paired_fit_tokens":alternate[s],
            "coverage_differs":(focus[s]>0)!=(alternate[s]>0)} for s,v in hold.items()}
        assert (len(query),len(relative),len(participating))==(11,11,{"a_high":11,"a_low":0}.get(stem,4 if stem.endswith("high") else 0))
        assert comparisons["query_relative"] == (4 if stem.startswith("b") else len(participating))
        assert not word_roots(b,(b.q,),query)&word_roots(b,(b.q,b.r,*b.foils),b.held)
        assert not word_roots(b,(b.r,),relative)&word_roots(b,(b.q,b.r,*b.foils),b.held)
        if not participating:
            assert not word_roots(b,(b.q,),query)&word_roots(b,(b.r,),relative)
        manifest[stem]={"block":"SEABOR","overlap_count":len(participating),"condition":stem.rsplit("_",1)[1],
            "design":stem[0].upper(),"replicate":int(stem[1]) if stem.startswith("b") else 1,
            "sha256":sealed.checksum(raw),"shared_meanings":comparisons,
            "original_query_meanings_retained":len(query&b.fit),
            "original_relative_meanings_retained":len(relative&b.fit),
            "query_length_histogram":dict(length_counts(b,b.q,query)),
            "relative_length_histogram":dict(length_counts(b,b.r,relative)),
            "tokens_l1_to_original_relative_fit":distance(focus,counts(b,b.r,b.fit)),
            "tokens_l1_to_paired_relative_fit":distance(focus,alternate),
            "relative_length_l1_to_original":distance(length_counts(b,b.r,relative),length_counts(b,b.r,b.fit)),
            "held_relative_types_covered":sum(focus[s]>0 for s in hold),
            "held_relative_type_disagreements":discrepancy(focus,alternate,hold)[0],
            "held_relative_token_disagreements":discrepancy(focus,alternate,hold)[1],
            "relative_coverage_by_opaque_held_sign":per_sign}
    source.write_once(OUT/"conditions.json",manifest)
    print("Wrote eight fixed single-panel inputs and their checksums.")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=["inventory","emit"],default="inventory",nargs="?")
    if cli.parse_args().action=="emit":
        emit()
    else:
        _,_,blocks=original()
        stats={b.name:inventory(b,blocks[1-i]) for i,b in enumerate(blocks)}
        source.write_once(OUT/"support.json",stats)
        source.write_once(OUT/"qualifications.json",qualifications(*blocks))
        print(json.dumps(qualifications(*blocks),sort_keys=True,indent=2))
