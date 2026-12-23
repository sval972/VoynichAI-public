from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E140/v1');r=load('data/metadata/E140_preregistration.json')
for p,h in r['inputs'].items():assert sha(p)==h
cells=[];tables=[]
def value(source,pointer,formatter='plain'):
 z=load(source)
 for key in pointer:z=z[key]
 rendered=f'{z*100:.4f}%' if formatter=='percent4' else str(z)
 cells.append(dict(source=source,source_sha256=sha(source),pointer=pointer,value=z,formatter=formatter,rendered=rendered,table_index=len(tables),row_index=current_row,col_index=current_col))
 return rendered
def table(title,columns,specs):
 global current_row,current_col
 rows=[]
 for current_row,(label,entries) in enumerate(specs):
  row=[label]
  for current_col,(source,pointer,fmt) in enumerate(entries,start=1):row.append(value(source,pointer,fmt))
  rows.append(row)
 t=dict(title=title,columns=columns,rows=rows);tables.append(t)
 return '\n'+title+'\n\n'+'|'+'|'.join(columns)+'|\n|'+'|'.join(['---']*len(columns))+'|\n'+'\n'.join('|'+'|'.join(row)+'|' for row in rows)+'\n'
def v(p,k,fmt='plain'):return p,k,fmt
p134='results/E134/v1/decision.json';p135='results/E135/v1/validation.json';p136='results/E136/v1/summary.json';p137='results/E137/v1/summary.json';p138='results/E138/v1/summary.json';p139='results/E139/v1/summary.json'
t1=table('Table 1. Source-layout and provisional annotation scope',['Record','Count'],[('Fixed native training lines',[v(p134,['total_lines'])]),('Certified isolated lines',[v(p134,['isolated_lines'])]),('Source-linked annotation lines',[v(p135,['source_linked_lines'])]),('Separate witness records',[v(p135,['separate_witness_records'])]),('Candidate regions',[v(p135,['candidate_regions'])]),('Overlapping uncertainty regions',[v(p135,['overlapping_uncertainty_regions'])])])
t2=table('Table 2. Known-shape accuracy and blank refusal before a distance cutoff',['Representation','Known correct','Known total','Wrong known','Blank false assignments','Blank total'],[(rep,[v(p136,['nonblank_results',rep,'correct']),v(p136,['nonblank']),v(p136,['nonblank_results',rep,'wrong']),v(p136,['blank_false_assignments',rep]),v(p136,['blank'])]) for rep in ['raw','contrast','centered-binary']])
t3=table('Table 3. Constructed unknowns and the all-known-retention cutoff',['Representation','Exact unknown collisions','Unknown forced labels','Known retained','Unsupported accepted','Unsupported total','Cutoff'],[(arm,[v(p137,['old_exact_collisions' if arm=='old' else 'aspect_exact_collisions']),v(p137,['old_false_known_assignments' if arm=='old' else 'aspect_false_known_assignments']),v(p138,[arm,'known_retained_correct']),v(p138,[arm,'unsupported_accepted']),v(p138,[arm,'unsupported']),v(p138,[arm,'tau'])]) for arm in ['old','aspect']])
t4=table('Table 4. Frozen nuisance-grid transport',['Representation','Correct accepted','Known total','Correct coverage','Wrong accepted','Rejected/tied','Blank rejected','Blank total'],[(arm,[v(p139,[arm,'correctly_accepted']),v(p139,[arm,'known_n']),v(p139,[arm,'correct_acceptance_fraction'],'percent4'),v(p139,[arm,'wrongly_accepted']),v(p139,[arm,'rejected_or_tied']),v(p139,[arm,'blank_rejected']),v(p139,[arm,'blank_n'])]) for arm in ['old','aspect']])
text='''# Visual-match controls for manuscript research: geometry, information loss and unsupported readings

Internal methods note, version0.1. VoynichAI,2026-10-01. Preliminary synthesis of E134–E139 with earlier source-image work. This is an unpublished research record. Original authorship, novelty, broader prior art, independent paleography and publication readiness remain unresolved.

## Abstract

A visually close image match can be created by source-layout contamination, preprocessing information loss or a classifier that always chooses a known class. We document these distinct failure modes with fixed training-image rectangles and reproducible artificial shape controls. Perfect recognition of known synthetic shapes coexists with false labels on textured blanks. Independent-axis resizing creates exact matches between different source shapes; aspect preservation removes those constructed collisions but does not solve refusal of unfamiliar inputs. Fixed distance ranges overlap, and frozen methods fail a separately registered nuisance-grid readiness test. These findings constrain the project pipelines, without assigning any manuscript sound or meaning.

## Source grounding and prior work within the project

E033/E034localized predetermined terminal examples through documentary image mappings and conservative viewing masks. E045retained competing r/m, l/m and iin/m relationships, source-guided provisional readings and an unmapped case. Those informed image reviews did not certify common-letter identity, meaning or independent paleographic truth. E100showed that the retained BiblIA ALTO String elements contain whole lines with spaces and editorial markup, so element boundaries cannot be silently treated as words.

E134adds a fixed rectangular isolation test on already exposed training/discovery images. E135adds a deliberately provisional source-linked annotation schema with overlapping uncertainty. The geometry validator checks source bytes, coordinate bounds and witness references; annotation placement remains primed-assistant judgment. No witness merger, corpus correction or certified OCR target follows.
'''+t1+'''
## Fixed image representations and refusal policies

We use a histogram-based Otsu threshold. The official implementation documentation describes maximization of separation between the two intensity classes. Our application chooses dark pixels with gray<=threshold, resolves ties at the lowest threshold and treats constant-gray images as degenerate empty support. These are explicitly recorded application policies. The original method is credited through its verified bibliographic record; its complete paper was not read in this synthesis. [Official thresholding documentation](https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_thresholding.html), [Otsu1979 publisher-deposited metadata](https://api.crossref.org/works/10.1109/TSMC.1979.4310076).

Artificial ring, hook, stem and double-hook shapes provide known generator classes. Translation, brightness, texture and stroke width vary under a fixed recipe. Raw grayscale, median-background contrast and tight Otsu support resized to a centered square are compared without selecting a manuscript reader. A shared gate rejects degenerate masks or insufficient foreground support.
'''+t2+'''
Known-class success and refusal answer different questions. Textured blank backgrounds pass the foreground gate and receive known labels. This establishes a concrete project-pipeline failure, without asserting that every image model or binarizer behaves this way.

## Exact normalization collisions and score overlap

Independent-axis tight resizing maps every filled rectangular support to the same filled square. Distinct horizontal bar, wide vertical bar and square controls therefore exactly match the normalized stem reference. A deterministic transform cannot recover distinctions it has erased from its output. This constructed counterexample was exposed in correctness fixtures; it is not a fresh random-sample discovery or novel normalization theorem.

An aspect-preserving transform fits the longest side to the same target extent, rounds the other dimension and centers the result. It removes the exact collisions among these examples and keeps all reused known controls correctly classified. Every constructed unknown still receives a known class before distance refusal.
'''+t3+'''
For a closed acceptance rule distance<=tau to retain every correctly recognized known example, tau must reach the largest known nearest distance. To refuse every uniquely classified unsupported example passing the original gate, tau must remain below its smallest nearest distance. The measured supports overlap for both representations, so no such single cutoff exists on this finite control set. This is a deterministic separation statement; it is not a population error estimate.

![Constructed normalization collisions](../../../results/E137/v1/collision_review.png)

![Known and unsupported score support](../../../results/E138/v1/distance_separation.png)

## Frozen nuisance transport

Templates, transforms, gate and cutoffs remain frozen for a registered grid with new rotations, shear, blur, ink contrast, texture and background slope. Intentional clean baselines and one constant blank duplicate earlier pixels. Engineering fixture exposure and baseline reuse are documented. No control is deleted and no threshold is refitted.
'''+t4+'''
The requirement was correct acceptance of at least ninety percent of the known controls together with refusal of every blank. Both methods miss the joint endpoint. Aspect preservation is materially better on this artificial grid, but its accepted-known coverage falls below the registered level. Previous unsupported-shape failures remain open even where blank refusal improves.

![Frozen nuisance transport](../../../results/E139/v1/transport_summary.png)

## Reproduction and limitations

Exact protocols, source hashes, recipes, all scores, failed predictions, unit fixtures and independent numerical verifiers are retained under the experiment manifests. Original image bytes, witness distinctions and uncertainty remain immutable. All native image selection here uses previously exposed training material; the final native test remains computationally closed.

Synthetic generator labels do not establish manuscript glyph segmentation, allograph identity, phonetics or word meaning. Artificial nuisance factors are not a handwriting population sample. The same reviewer has seen the selected manuscript clues, so its candidate geometry is not independent paleography. Adaptive control reuse is separate from the frozen nuisance-grid endpoint. No confidence interval, language posterior, broad copying-family rejection or decipherment claim is made.

The internal diagnostic note is not a publication-ready novelty claim. Histogram thresholding, aspect preservation and rejection requirements have substantial prior methodological history; a full primary-literature review and external assessment would be required before making a contribution claim.

## Next research gate

Audit the already retained known-script image and line-coordinate records for geometric benchmark readiness. Keep transcription/editorial policy uncertainties, whole-line element semantics and rights/source distinctions visible. This can support a qualified source-image benchmark design; it cannot reopen historical final-letter prevalence or supply certified native glyph labels automatically. Further same-grid cutoff tuning is closed.

## Plain-language explanation

We checked three different problems that can make a picture match misleading. First, a crop can contain strokes from another line or a drawing. Second, stretching shapes can make different originals identical. Third, a program can force every unfamiliar or blank picture into one of the shapes it knows.

One method recognized every known artificial example, yet still invented shapes in textured blanks. Keeping proportions helped, but an unfamiliar plus sign could still score closer than some genuine known examples. A single cutoff could not keep all the genuine examples and reject all the false ones. When we froze the methods and tested new distortions, the registered requirements still failed.

These are useful checks for building a reader, rather than a translation. Next we will verify picture-to-transcription links in a known writing system before designing a source-image benchmark. Voynich sound values, language and meanings remain unknown.

## Method reference and source status

Nobuyuki Otsu, A Threshold Selection Method from Gray-Level Histograms, IEEE Transactions on Systems, Man, and Cybernetics, volume9, issue1, pages62–66, January1979; DOI10.1109/TSMC.1979.4310076. Citation fields verified in the preserved Crossref publisher-deposited record. IEEE's web page required a browser verification challenge; it was not bypassed. Official documentation supplies the method description. Full original paper and broader prior art remain unread in this synthesis.
'''
P=Path('papers/image_controls/v0.1');P.mkdir(parents=True,exist_ok=False);(P/'manuscript.md').write_text(text,encoding='utf-8');dump(O/'numeric_cells.json',cells);dump(O/'tables.json',tables);dump(O/'synthesis.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),manuscript=(P/'manuscript.md').as_posix(),sha256=sha(P/'manuscript.md'),numeric_cells=len(cells),tables=len(tables),internal_only=True,no_new_analysis=True,no_novelty_or_translation=True));dump(O/'access_summary.json',dict(queries=2,open_click=3,metadata_downloads=1,web_failures=['IEEE challenge','Crossref web-reader error'],metadata_source='publisher-deposited Crossref record; original paper unread',docs_source='official scikit-image thresholding documentation',original_paper_read=False));print(dict(tables=len(tables),numeric_cells=len(cells)))