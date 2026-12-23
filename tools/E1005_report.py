def render(a):
 p=a['projection'];v=None if p is None else p['inventory'];text='''# E1005 — Pinned tree inventory and directory-object checks

## Plain-language explanation

**Question.** Does one complete file-listing reproduce its reported directory
checksums, and does it name unique candidates for the two background archives?

**Approach.** Keep one exact tree URL fixed. Two separate readers check source
frames and reconstruct each directory's Git object from names, modes and
reported child identifiers. Compare all node/certificate ledgers and root bytes.
Owned tests compare both serializers with Git's object builder in a separate
project-local bare test repository; the main repository's objects/refs are not
used as fixture storage. No listed file payload is requested or executed.

**Findings.** '''
 if v is None:text+='The inventory/object-consistency question is unassessed. No source node count, directory result or archive-absence conclusion is supplied.'
 else:text+='The registered root/directory condition is '+str(a['prediction_pass'])+'. Returned metadata contains '+str(v['returned_nodes'])+' nodes and '+str(v['directory_certificates'])+' directory certificates, with '+str(v['mismatched_directory_count'])+' local digest mismatches. The unique ordinary positive-reported-size background-candidate condition is '+str(a['background_candidate_condition'])+'.'
 text+='''

**Limitations.** A Git tree checksum covers its names, modes and referenced object
IDs, not the file-size metadata supplied alongside it. It does not verify blob
bytes, availability, ZIPformat, images, trajectories, rights, author/date,
signature, data roles, physical ink or native units. A filename may name a
pointer or another format. Internal consistency under the frozen UTF8/Gitmode
interpretation is not independent provider or historical truth. A root checksum
can still match when a descendant's metadata fails; every directory is checked
separately using reported child IDs, without repairing a preferred tree.

Reader/runtime/serialization/provider provenance is shared, and the same agent
checks both implementations; Git is a third software oracle on owned examples,
not a second source or paleographic witness. The source's metadata order,
Unicode, modes, sizes and repeated object references remain intact. Repeated
IDs are not counted as independent observations. Unknown/refused/truncated data
does not become zero, and a complete empty tree is a different observation.

**Next step.** Any useful literal candidate still needs a separately registered
input-role/rights/uncertainty and format/byte-identity intake before acquisition.
Do not follow listed links, choose another match/path/name/window, enlarge caps,
or acquire evaluation archives or members. File sizes and contents require new
evidence. This inventory does not qualify native/H012image analysis or decode text.

## Scope and preservation

Complete source-order node and directory-certificate ledgers, root payloads,
source bytes/checksums, separate witnesses and original bounded reading are
retained. Owned tests cover Gitordering, NFC-distinct Unicode, special modes,
duplicate references, deep mismatch with matching root, size-only changes,
truncation, empty/unavailable cases and both-position metadata/ledger/root faults.
No original source result is repaired or rerun. The unexecuted initial generic
metadata templates are retained; scientific entries delegate to full-ledger code.

Whole returned metadata remains DEVELOPMENT/conservatively quarantined with
native-example membership NOT_VERIFIED. Counts are engineering metadata, not
protected text/image statistics or features. No blob/archive/code/pixel/label/
stroke/native/protected entity or corpus/physical/H012admission, fitted model,
calibration or role assignment. Preserve all27originalpartials/absences,
47/28/26roles/exclusions/exposures, LFS and local commit map. Foreign IDs remain
separate; E1002's earlier window is not retroactively pinned by these checks.
All artifacts/cache/TEMP local; no push/publication/contact/cloud/install/reset.
No language, cipher family, key, sound, meaning or decipherment is established.
'''
 return text
