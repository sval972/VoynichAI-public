"""Token-bounded two-page400dpi derivative; resource caps unchanged."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[1]
names=['E824_io.py','E824_contract.py','E824_reference.py','E824_geometry.py','E824_render_process.py','audit_E824.py','run_E824_geometry.py','run_E824_geometry_audit.py','run_E824_pre_view.py','run_E824_final.py','prepare_E824_next_view.py','render_E824.py','record_E824_observation.py','qualify_E824.py','freeze_E824.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E824','E828').replace('[29,30,31,32,33,34,35,36]','[16,31]').replace('[28,29,30,31,32,33,34,35]','[15,30]').replace('[[29,32],[33,36]]','[[16,16],[31,31]]')
 s=re.sub(r'\b216\b','400',s).replace('at216dpi','at400dpi').replace('eight fixed pages','two fixed pages').replace('ALL_EIGHT','ALL_TWO')
 if name in ['audit_E824.py','render_E824.py']:s=re.sub(r'(!=|==|<)8(?!\d)',lambda m:m[1]+'2',s)
 if name=='E824_contract.py':
  a=s.index('def pixels(');b=s.index('def aggregate(',a)
  s=s[:a]+'''def pixels(w,h,rot,unit):
    from fractions import Fraction
    if type(w) not in [int,float] or type(h) not in [int,float] or not math.isfinite(w) or not math.isfinite(h) or min(w,h)<=0 or type(rot) is not int or rot%90 or type(unit) not in [int,float] or unit!=1:raise ValueError('geometry')
    values=[Fraction(str(x))*Fraction(400,72) for x in [w,h]]
    shape=[(v.numerator+v.denominator-1)//v.denominator for v in values]
    if rot%360 in [90,270]:shape.reverse()
    if shape[0]*shape[1]>24000000:raise ValueError('page pixel bound')
    return shape

'''+s[b:]
 if name=='E824_reference.py':
  a=s.index('def pixels(');b=s.index('def aggregate(',a)
  s=s[:a]+'''def pixels(w,h,r,u):
    from decimal import Decimal,ROUND_CEILING
    if any(type(x) not in (int,float) or not math.isfinite(x) or x<=0 for x in [w,h]) or type(r)!=int or r%90 or type(u) not in (int,float) or u!=1:raise ValueError('box/rotation/unit')
    if r%180:w,h=h,w
    shape=[int((Decimal(str(x))*Decimal(400)/Decimal(72)).to_integral_value(rounding=ROUND_CEILING)) for x in [w,h]]
    if math.prod(shape)>24000000:raise ValueError('pixels')
    return shape

'''+s[b:]
 if name=='audit_E824.py':s=s.replace('INSTRUCTIONS_PARTIAL_OR_UNKNOWN','FORMS_OR_PREFIX_LINKS_PARTIAL_OR_UNKNOWN').replace('instruction_anchors=anchors','source_record_anchors=anchors').replace('instruction_decision.json','source_record_decision.json')
 if name=='freeze_E824.py':s=s.replace('E828_WILLIS_WORD_COMPOSITION_PROTOCOL.md','E828_WILLIS_FIXED_400DPI_PRESENTATION_PROTOCOL.md').replace("registration_commit='958890af5'","registration_commit='2e8b71f61'")
 if name in ['audit_E824.py','render_E824.py']:assert '167772160' in s and '97772160' not in s
 (R/'tools'/name.replace('E824','E828')).open('xb').write(s.encode('utf8'))
print('E828 two-page400dpi derivative built; exact cap167772160 unchanged.')
