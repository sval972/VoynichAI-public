# E2412 calibration tables

The [frozen comparison](../../experiments/E2412_CALIBRATION.md) set the benchmark at 0.016962000 bits from plain Latin. Each line is one mask on a work. Variants share their source and do not increase the independent sample size.

Gain is added minus base, net is added minus disrupted, outside excludes recent exact returns, worst drops one assessment sheet. Fixed-fit central 95% intervals resample sheets. The last three columns count overlapping fitting positions, movable positions and actual changes.

|Work, mask, treatment|Gain|Net|Outside|Worst|Low|High|Meets rule|Fitting|Movable|Changed|
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
|Latin-IT-plain|0.03913|0.01178|0.03980|0.03715|0.03285|0.04578|yes|78008|18089|8021|
|Latin-ZL-plain|0.03392|0.00398|0.03369|0.03228|0.02696|0.04113|yes|30560|4163|1933|
|Latin-IT-spelling|0.02559|0.00853|0.02596|0.02492|0.02118|0.02992|yes|78008|27779|11163|
|Latin-IT-spacing|0.02967|0.00835|0.02991|0.02885|0.02425|0.03511|yes|78008|19951|8893|
|Latin-ZL-spelling|0.02249|0.00212|0.02233|0.02085|0.01579|0.02900|yes|30560|6311|2699|
|Latin-ZL-spacing|0.02197|0.00246|0.02178|0.02052|0.01688|0.02752|yes|30560|4458|1973|
|Gothic-IT-plain|0.04532|0.01402|0.04644|0.04286|0.03700|0.05416|yes|78008|18714|9647|
|Gothic-IT-spelling|0.03284|0.00959|0.03357|0.03038|0.02563|0.04083|yes|78008|24018|11220|
|Gothic-IT-spacing|0.02946|0.00973|0.02996|0.02867|0.02480|0.03433|yes|78008|19260|10016|
|Gothic-ZL-plain|0.03200|0.00726|0.03270|0.02931|0.02354|0.04198|yes|30560|4039|2105|
|Gothic-ZL-spelling|0.01440|0.00191|0.01478|0.01334|0.00972|0.01929|no|30560|5481|2536|
|Gothic-ZL-spacing|0.01934|0.00313|0.01971|0.01800|0.01411|0.02534|yes|30560|3954|2061|
|Farmer-IT-plain|0.19579|0.07119|0.19579|0.18541|0.17399|0.22273|yes|78008|19802|8207|
|Farmer-IT-spelling|0.14583|0.06039|0.14586|0.14298|0.13350|0.15837|yes|78008|27821|11110|
|Farmer-IT-spacing|0.15196|0.05912|0.15159|0.14969|0.13897|0.16512|yes|78008|18929|8082|
|Farmer-ZL-plain|0.15665|0.04922|0.15768|0.15382|0.13683|0.17598|yes|30560|5771|2477|
|Farmer-ZL-spelling|0.10934|0.03566|0.10999|0.10615|0.09199|0.12701|yes|30560|7480|3259|
|Farmer-ZL-spacing|0.11379|0.03471|0.11417|0.11111|0.09691|0.13014|yes|30560|4981|2106|

## Independent seeds

A linked draw is an intentionally large effect. Layouts are paired by draw. Wilson intervals describe uncertainty over seeds of this generator only.

|Family|Mask|Positive / 20|95% interval|Average gain|Range|
|---|---|---:|---|---:|---|
|repeat|IT|0|0.0% to 16.1%|-0.000124|-0.001307 to 0.001296|
|repeat|ZL|0|0.0% to 16.1%|-0.000502|-0.002375 to 0.001669|
|repeat|joint|0|0.0% to 16.1%|—|—|
|link|IT|20|83.9% to 100.0%|1.614369|1.594916 to 1.630500|
|link|ZL|20|83.9% to 100.0%|1.597417|1.561047 to 1.622980|
|link|joint|20|83.9% to 100.0%|—|—|
