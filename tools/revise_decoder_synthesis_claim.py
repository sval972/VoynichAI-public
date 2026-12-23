import sys,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha
arc=ROOT/'tmp/pdfs/E096_build1';arc.mkdir()
for name in ['papers/decoder_controls/v0.2/manuscript.md','output/pdf/voynich_decoder_controls_v0_2.pdf','results/E096/v1/pdf_build.json','tools/write_decoder_synthesis_v2.py']:
 p=ROOT/name;dest=arc/p.name;assert p.resolve().is_relative_to(ROOT.resolve()) and dest.resolve().is_relative_to(ROOT.resolve());shutil.copyfile(p,dest)
# Final path remains stable; original first-build PDF is preserved before re-rendering.
p=ROOT/'output/pdf/voynich_decoder_controls_v0_2.pdf';assert sha(p)==sha(arc/p.name);p.unlink()
a='Under the occurrence objective, a selected wrong Hebrew key can receive more dictionary hits than the true key on separate passages because repeated omitted words receive misleading replacements.'
b='Under the occurrence objective, a selected wrong Hebrew key receives more dictionary hits than the true key on the estimation passage because repeated omitted words receive misleading replacements. The same selected key scores below the true key on both later passages; the certificate concerns the estimation objective and does not claim that its advantage generalizes.'
for name in ['papers/decoder_controls/v0.2/manuscript.md','tools/write_decoder_synthesis_v2.py']:
 p=ROOT/name;s=p.read_text();assert a in s;p.write_text(s.replace(a,b),encoding='utf-8')
dump(ROOT/'results/E096/v1/editorial_revision.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),reason='During page review, narrowed incorrect generalization in first-build section 4: E073 wrong-key hit advantage occurs only on estimation, not on the two later passages.',originals={p.relative_to(ROOT).as_posix():sha(p) for p in arc.iterdir()},data_or_protocol_changed=False))
claims=load('results/E080/v1/documentary_claims.json')
for id,name,pages,anchors,interpretation in [
 ('R6','phipson_smyth',[1,3,6],['corrected 9 February 2011','exactly zero'],'Do not report zero probability from zero exceedances; our conservative rank includes the observed configuration.'),
 ('R7','hemerik_goeman',[3,9,12,13],['group structure','identity map','stochastically larger'],'Permutation validity requires a suitable group/invariance null. Our ranks diagnose conditional order, not a universal nonlanguage null.'),
 ('R8','cawley_talbot',[2,24,25],['integral part','independently in each trial'],'Selection must be included in evaluation. Our fixed-family replay is narrower than replaying the entire adaptive research pipeline.')]:
 p='data/processed/E096_source_reading/'+name+'_pages.json';claims.append(dict(id=id,derivative=p,derivative_sha256=sha(p),pages=pages,anchors=anchors,interpretation=interpretation))
dump(ROOT/'results/E096/v1/documentary_claims.json',claims)
dump(ROOT/'results/E096/v1/operational_notes.json',dict(initial_acquisition_attempt='Global Python lacked pypdf; failed at import before any network or output directory creation. Same saved acquisition script then succeeded with bundled PDF runtime.',initial_read_attempt='Read-only inspection expected an E089 root summary; actual language summaries were discovered and read. No result changed.',raw_source_attempts=3,new_primary_papers=3,downloaded_bytes=sum(r['bytes'] for r in load('data/metadata/E096_source_manifest.json')['attempts']),pdf_marker_run_once=True))
