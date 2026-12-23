from pathlib import Path
p=Path('tools/report_E163_posterior_length.py');s=p.read_text(encoding='utf-8-sig');mapping={'All{s':'All {s','64original':'64 original','64software':'64 software','fourarms':'four arms','twodecoders':'two decoders','T40 emission':'T40 emission','fourlengths':'four lengths','fourtimes':'four times','block1/2/4/8times':'block 1/2/4/8 times','repeat{z':'repeat {z','T{z':'T{z','labels{z':'labels {z','log margin{z':'log margin {z','all{v':'all {v','and{v':'and {v','on{len':'on {len','of64background':' of 64 background','Prediction1{status':'Prediction 1 {status','prediction2{status':'prediction 2 {status'}
for a,b in mapping.items():s=s.replace(a,b)
p.write_text(s,encoding='utf-8')
p=Path('tools/report_E164_singleton.py');s=p.read_text(encoding='utf-8-sig');mapping={'All{s':'All {s','and{s':'and {s','has64original':'has 64 original','and64software':'and 64 software','all{v':'all {v','and{v':'and {v','512 E163beam':'512 E163 beam','labelID{z':'label ID {z','logratio{z':'log ratio {z','repeat{z':'repeat {z','probability0.8':'probability 0.8','probability0.2':'probability 0.2','empty0.4096':'empty 0.4096','character0.5008':'character 0.5008','characters0.0896':'characters 0.0896','T40/A64':'T40/A64','is80%':'is 80%'}
for a,b in mapping.items():s=s.replace(a,b)
p.write_text(s,encoding='utf-8')
