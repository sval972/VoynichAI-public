from pathlib import Path
import sys,shutil,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E322_editorial_repair_v2.json')
for p,h in {**reg['code'],**reg['outputs_before_repair']}.items():assert sha(p)==h,p
archive=Path('results/E322/v1/original_editorial_v1');assert not archive.exists();archive.mkdir();copies=[]
for p,h in reg['outputs_before_repair'].items():
 src=Path(p);dst=archive/src.name;assert not dst.exists();shutil.copyfile(src,dst);copies.append(dict(original=p,preserved=dst.as_posix(),sha256=h))
words='''allfour=all four
historicalqueries=historical queries
finishone=finish one
andtwo=and two
outputview=output view
artificialheldout=artificial heldout
exactnonempty=exact nonempty
jointlikelihood=joint likelihood
uniformfourclass=uniform four class
ordertwo=order two
additivealpha=additive alpha
Bletters=B letters
byB=by B
everyaction=every action
everycomplete=every complete
writingpath=writing path
Historicalcontrols=Historical controls
ruleinventory=rule inventory
recoverynegatives=recovery negatives
previouspaper=previous paper
Modelconditional=Model conditional
overindividual=over individual
differentword=different word
originalsource=original source
strictlybelow=strictly below
lexicalties=lexical ties
treebranch=tree branch
terminalword=terminal word
verifiedanswer=verified answer
everylabelled=every labelled
fixedslots=fixed slots
Every actualword=Every actual word
first-action=first action
qualifiedfirst-action=qualified first action
first-actionbound=first action bound
originalword=original word
inputrule=input rule
ruleweights=rule weights
ALLavailable=ALL available
unuseddomains=unused domains
outsidecharacters=outside characters
letterlabels=letter labels
twoartificial=two artificial
exactinteger=exact integer
wordmixtures=word mixtures
rawsource=raw source
heldoutjoint=heldout joint
futurelikelihood=future likelihood
candidateweights=candidate weights
sourcecontexts=source contexts
maximumsingle=maximum single
emptyword=empty word
uniquelyimplies=uniquely implies
outputprobability=output probability
conditionaloutput=conditional output
frozen trainposterior=frozen train posterior
PRODUCT likelihoods=PRODUCT likelihoods
samebudget=same budget
fourhistorical=four historical
Exactcalculations=Exact calculations
Voynichletters=Voynich letters
unknownkey=unknown key
unknownmap=unknown map
registerednative=registered native
defensibleconstraints=defensible constraints
fixedhistorical=fixed historical
exactbindings=exact bindings
Oldeditions=Old editions
originalE=original E
timefailure=time failure
separatelybudgeted=separately budgeted
suppliedsource=supplied source
exactletter=exact letter
Voynichtranslations=Voynich translations
externalpeer=external peer
heldoutword=heldout word
extraCPUtime=extra CPU time
itsoriginalbudget=its original budget
sourceletter=source letter
source/key aliases=source/key aliases
moretext=more text
sourceidentities=source identities
fullpermutation=full permutation
frozen posteriors=frozen posteriors
suppliedtinyfamily=supplied tiny family
sourcecounts=source counts
samefinite=same finite
sourcelearning=source learning
symbolvalues=symbol values
sourceprior=source prior
actualword=actual word
samefinitefamily=same finite family
originalbudget=original budget
wordpair=word pair
originalwordtargets=original word targets
everycase=every case
previousresults=previous results
frozenprotocol=frozen protocol
source/rule=literals/source/rule'''
pairs=[line.split('=',1) for line in words.splitlines()]
for p in ('papers/component_cipher_controls/v0.4/manuscript.md','reports/E322_INTERNAL_METHODS_V04_REPORT.md'):
 text=Path(p).read_text(encoding='utf-8');text=re.sub(r'\bv (0\.[34])',r'v\1',text);text=re.sub(r'\bE (\d{3})\b',r'E\1',text)
 for old,new in sorted(pairs,key=lambda pair:-len(pair[0])):text=text.replace(old,new)
 text=text.replace('at64','at 64').replace('at8','at 8').replace('at1','at 1');Path(p).write_text(text,encoding='utf-8')
Path('papers/component_cipher_controls/v0.4/audit_status.md').write_text('Pending independent v2 audit. First draft and failed v1 document check preserved; editorial links and spacing corrected.\n',encoding='utf-8');dump('results/E322/v1/editorial_repair_v2.json',dict(status='repaired_pending_audit',scientific_values_unchanged=True,original_drafts=copies,first_failure_preserved=True));print('First drafts retained; only manuscript/report formatting repaired')
