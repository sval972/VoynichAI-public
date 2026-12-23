"""Required bounded identity history lookup, without retrieval or pixel access."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R))
from tools.lookup_source_history import drive
from tools.E896_common import read,write,sha,now
assert not (R/'data/metadata/E901_preregistration.json').exists()
q=dict(url='https://collections.library.yale.edu/iiif/2/1006104/full/full/0/default.jpg',
       sha256='1a7e9d3d9e6c647d73899317cf21c2967ded0e30517c5020e7c2093f6d99f265',PDF_pages=[])
h=drive('data/metadata/OP006_source_history_index.json',q,'data/metadata/E901_source_history.json')
prior=['reports/E124_ANCHOR_IMAGE_REPORT.md','experiments/E124_image_readiness_protocol_v1.md',
       'data/metadata/E124_visual_exposure.json','data/metadata/E124_preregistration.json',
       'reports/E126_BOTANICAL_COMPATIBILITY_REPORT.md','experiments/E126_botanical_compatibility_protocol_v1.md',
       'data/metadata/E126_preregistration.json','reports/E708_RESEARCH_DECISION_NOTE.md']
write('data/metadata/E901_history_review.json',dict(utc=now(),lookup_status=h['status'],
    prior_documents={p:sha(p) for p in prior},
    known_prior_identity='E124 f16r Yale canvas1006104 original JPEG, reused by E126',
    prior_exposure='Public discovery example, primed whole-page/crop E124 and botanical E126 review',
    closed_scopes='E124 source/visual and E126 botanical scopes remain closed; no same-clue name-rule tuning',
    no_claim_of_first_use_independence_or_pristine_data=True,
    proposed_scope='Recorded metadata reconciliation only, no retrieval/raw image hashing/decoding/viewing',
    lookup_index_or_substring_miss_cannot_prove_novelty=True))
print('E901 bounded source-history prerequisite recorded; no acquisition or body read.')
