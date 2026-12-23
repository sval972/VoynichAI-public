"""Hand metadata fixtures, no source PDF or font-program decoding."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
assert io.verify(io.OWNED_MANIFEST,'bundled')
from pypdf.generic import DictionaryObject as D,NameObject as N,ArrayObject as A,DecodedStreamObject as Stream
from tools.E1089_font_A import font_record as left
from tools.E1089_font_B import font_record as right
checks=0
def check(v):
    global checks
    assert v;checks+=1
class Doc:
    def __init__(self,mapping,streams=()):self.mapping=mapping;self.streams=streams
    def xref_length(self):return 100
    def xref_get_key(self,x,k):return self.mapping.get((x,k),('null','null'))
    def xref_is_stream(self,x):return x in self.streams
    def xref_object(self,x):return '<< /a 9 0 R >>'
def pfont(kind='Type1',base='Helvetica',programs=(),child=False,charprocs=False):
    f=D({N('/Subtype'):N('/'+kind),N('/BaseFont'):N('/'+base)})
    target=f
    if child:
        target=D({N('/Subtype'):N('/CIDFontType2')});f[N('/DescendantFonts')]=A([target])
    if programs:target[N('/FontDescriptor')]=D({N('/'+k):Stream()for k in programs})
    if charprocs:f[N('/CharProcs')]=D({N('/a'):Stream()})
    return f
cases=[('standard','Type1','Helvetica',[],False,False,'STANDARD_FONT_SUBSTITUTE_DECLARED'),('unembedded','TrueType','UnownedFont',[],False,False,'UNSUPPORTED_FONT_PROFILE'),('embedded','TrueType','OwnedFont',['FontFile2'],False,False,'EMBEDDED_FONT_PROGRAM_DECLARED'),('CID','Type0','OwnedCID',['FontFile3'],True,False,'EMBEDDED_FONT_PROGRAM_DECLARED'),('type3','Type3','Owned3',[],False,True,'EMBEDDED_TYPE3_CHARPROCS_DECLARED'),('missingtype3','Type3','Owned3',[],False,False,'UNSUPPORTED_FONT_PROFILE'),('ambiguous','TrueType','OwnedFont',['FontFile','FontFile2'],False,False,'UNSUPPORTED_FONT_PROFILE')]
for name,kind,base,programs,child,cp,want in cases:
    check(left(pfont(kind,base,programs,child,cp),'/F1')['classification']==want)
    mapping={};target=2 if child else 1
    if child:mapping.update({(1,'DescendantFonts'):('array','[2 0 R]'),(2,'Subtype'):('name','/CIDFontType2')})
    if programs:
        mapping[target,'FontDescriptor']=('xref','3 0 R')
        for i,key in enumerate(programs):mapping[3,key]=('xref',str(10+i)+' 0 R')
    if cp:mapping[1,'CharProcs']=('dict','<< /a 9 0 R >>')
    check(right(Doc(mapping,range(10,10+len(programs))),(1,'',kind,base,'F1',''))['classification']==want)
for name in ['Helvetica-Bold','Times-Italic','Courier-Oblique','Symbol']:
    check(left(pfont(base=name),'/F')['classification']=='STANDARD_FONT_SUBSTITUTE_DECLARED');check(right(Doc({}),(0,'','Type1',name,'F',''))['classification']=='STANDARD_FONT_SUBSTITUTE_DECLARED')
check(right(Doc({(1,'FontDescriptor'):('dict','<< /FontFile2 3 0 R >>')}),(1,'','TrueType','Owned','F',''))['classification']=='UNSUPPORTED_FONT_PROFILE')
bad=pfont('Type0',child=True);bad[N('/DescendantFonts')].append(D());
try:left(bad,'/F');accepted=True
except Exception:accepted=False
check(not accepted)
io.write(io.BASE+'/qualification/font_object_checks_v2.json',dict(status='PASS',checks=checks,hand_cases=len(cases),source_document_APIs=0));print('Owned font metadata hand oracles PASS.')
