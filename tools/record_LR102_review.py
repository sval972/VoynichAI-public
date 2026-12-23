"""Record completed, bounded manual review; no corpus admission or new views."""
from pathlib import Path
from datetime import datetime, timezone
import sys
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha

R=Path('results/LR102/v1')
assert not (R/'read_scope.json').exists()
pages=[1,2,4]+list(range(19,41))
read=[]
for n in pages:
    p=Path(f'data/processed/LR102_paper_readability/page_{n:03d}.txt')
    lines=p.read_text(encoding='utf-8').splitlines()
    read.append(dict(page=n,path=p.as_posix(),sha256=sha(p),nonempty_line_indices=[i for i,s in enumerate(lines,1) if s.strip()]))
renders=load('results/LR102/v1/render_receipt.json')
assert [p['page'] for p in renders['pages']]==[1,4,20,21,30,39]
dump(R/'read_scope.json',dict(recorded_utc=datetime.now(timezone.utc).isoformat(),text_read=read,scope='All nonempty readability lines on listed pages; first extraction calls were truncated and are NOT used as read attestations.',manual_attestation=True,whole_paper_read=False,full_proof_verified=False,figure_2_visually_checked=False,protected_or_native_or_dictionary_bodies_read=False,source_role='METHODS_DOCUMENTARY_DISCOVERY_ONLY',DCS_flag_semantics='UNKNOWN',scope_closed=True))
dump(R/'visual_view_receipt.json',dict(recorded_utc=datetime.now(timezone.utc).isoformat(),manual_attestation=True,actual_view_calls=6,selected_pages=[dict(page=p['page'],path=p['path'],sha256=p['sha256'],views=1) for p in renders['pages']],call_batches=[[1,4],[20,21,30,39]],fullpage_150dpi=True,no_crops_or_OCR=True,view_cap_exhausted=True,observations={'1':'Under-consideration header, author/title confirmed; final-edition equivalence unknown.','4':'Integer phoneme alphabet distinct from transliteration/Unicode representations.','20':'Greek rule notation, terminal/option/context forms and Devanagari render visibly; raw extracted Indic text unreliable.','21':'Figure1 schematic junction; explicitly not a precise physical model.','30':'Velthuis examples and prototype wording visible; text says verbs not yet treated.','39':'Restricted relation family, internal-analysis limitation and conditional conclusion visible.'},selection_qualification='Six pages were fixed before rendering. Topic labels in the selection ledger are broader than the strict FIRST-page wording: p21 is a diagram, not the first concrete example; p30 is the first application output, whereas ambiguity is already discussed p21. This is a recorded selection deviation, not a claim of strict first-occurrence compliance; no extra views.'))
claims=[
 ('C01','OBSERVATION',1,'Under consideration','Author-hosted prepublication wording; exact equivalence to final journal version remains unknown.'),
 ('C02','AUTHOR_METHOD',4,'50 phonemes','Formal alphabet uses integer phoneme units; transliteration and Unicode are separate representations.'),
 ('C03','AUTHOR_METHOD',20,'Juncture rewrite rules','External junctions, terminal rules, optional identity and left contexts are separately represented.'),
 ('C04','AUTHOR_METHOD',21,'ambiguous in analysis','Forward generation and inverse lexical analysis are different tasks; inverse analysis is ambiguous.'),
 ('C05','AUTHOR_METHOD',22,'a precomputation checks','Rule right prefixes must correspond to paths in the supplied inflected lexicon.'),
 ('C06','AUTHOR_LIMIT',24,'We do not give the details','Rule-matching service implementation is omitted; this body does not supply a complete runnable rule compiler.'),
 ('C07','AUTHOR_METHOD',29,'only the order','Enumeration order changes solution order rather than the declared complete solution set.'),
 ('C08','AUTHOR_LIMIT',32,'short particle words','Lexical and tagging ambiguity, semantic exceptions and short-word overgeneration require further constraints.'),
 ('C09','AUTHOR_REPORT_NOT_REPRODUCED',33,'2802','The author reports 2802 rules, including 2411 contextual rules; no complete inventory was acquired.'),
 ('C10','AUTHOR_LIMIT',34,'Details of this compiling process are omitted','The full sandhi-table generation process is omitted.'),
 ('C11','AUTHOR_DEFINITION',34,'zj =','An analysis decomposes each lexicon word as incoming prefix, free middle, outgoing left context and suffix; output retains middle/context and emits rule result.'),
 ('C12','AUTHOR_DEFINITION',35,'weakly non-overlapping','Strictness excludes empty lexicon words and nonterminal empty-output rules; weak non-overlap prevents consumed incoming prefixes from invalidating outgoing contexts.'),
 ('C13','AUTHOR_COUNTEREXAMPLE',37,'ice','The supplied context-overlap example produces an incorrect result if the stated hypothesis is ignored.'),
 ('C14','AUTHOR_LIMIT',38,'phantom phoneme','The stated classical-Sanskrit condition has a short-preverb exception handled through extra lexical/phantom machinery not developed here.'),
 ('C15','AUTHOR_LIMIT',39,'one-step parallel replacement','The method covers parallel disjoint external junctions, not general cascaded overlapping internal transformations.'),
 ('C16','OBSERVATION',30,'verbs are not yet treated','An editorial tension remains: p30 says verbs untreated; pp31–32 include a verb example and broader tense support. Do not infer a single clean implementation snapshot.'),
]
rows=[]
for cid,kind,n,anchor,claim in claims:
    p=Path(f'data/processed/LR102_paper_readability/page_{n:03d}.txt')
    lines=p.read_text(encoding='utf-8').splitlines()
    hits=[i for i,s in enumerate(lines,1) if anchor in s]
    assert hits,(cid,n,anchor)
    rows.append(dict(id=cid,status=kind,page=n,anchor=anchor,line_indices=hits,claim=claim))
dump(R/'source_claims.json',dict(source='literature/raw/LR102/tagger_author_v1.pdf',source_sha256=sha('literature/raw/LR102/tagger_author_v1.pdf'),claims=rows,source_claims_not_independently_linguistically_verified=True))
print(dict(read_pages=len(read),views=6,claims=len(rows)))
