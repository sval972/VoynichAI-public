# Invented challenge | Full denominators

Each condition has 100 independent source rows with two edits apiece. Row shows correct identifications out of 200. Correct requires both endpoints and the right row. A wrong call includes a confident position on the wrong row. Errors are signed (predicted minus true) and absolute mean separation errors in pixels among calls.

|Condition|Method|Row|Seams|Correct|Wrong|Refused|Wrong/all|Wrong/called|Mean error|Mean absolute|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|clean|shape|200|2118|2118|0|0|0.0000|0.0000|0.0000|0.0000|
|clean|linear|200|2118|122|1996|0|0.9424|0.9424|-5.7941|5.7941|
|ordinary|shape|200|2094|2072|6|16|0.0029|0.0029|0.0318|0.0645|
|ordinary|linear|200|2094|45|2049|0|0.9785|0.9785|-5.7775|5.7775|
|repeated|shape|200|2128|1934|186|8|0.0874|0.0877|-0.0170|1.1651|
|repeated|linear|200|2128|50|2078|0|0.9765|0.9765|-5.9258|5.9258|
|contact|shape|198|2084|2016|54|14|0.0259|0.0261|0.0000|0.2261|
|contact|linear|198|2084|217|1867|0|0.8959|0.8959|-3.1507|3.5345|
|damage|shape|200|2122|1678|194|250|0.0914|0.1036|0.0769|1.6549|
|damage|linear|200|2122|84|2038|0|0.9604|0.9604|-5.8313|5.8313|
|distractor|shape|198|2084|2062|14|8|0.0067|0.0067|0.0000|0.0482|
|distractor|linear|198|2084|64|2020|0|0.9693|0.9693|-5.8292|5.8292|

## Query comparison

Strict wins count unresolved and tied cases as failures. The distractor has no true change. For it W means a larger predicted value on the rendering with added interference. Mid gives ties and refusals half. Bounds put refusals at zero and one. All figures after the counts are proportions.

|Condition|Method|W|Tie|Loss|Unresolved|Mid|Worst|Best|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|clean|shape|100|0|0|0|1.0000|1.0000|1.0000|
|clean|linear|0|100|0|0|0.5000|0.5000|0.5000|
|ordinary|shape|99|1|0|0|0.9950|0.9950|0.9950|
|ordinary|linear|0|100|0|0|0.5000|0.5000|0.5000|
|repeated|shape|87|10|2|1|0.9250|0.9200|0.9300|
|repeated|linear|0|100|0|0|0.5000|0.5000|0.5000|
|contact|shape|100|0|0|0|1.0000|1.0000|1.0000|
|contact|linear|0|100|0|0|0.5000|0.5000|0.5000|
|damage|shape|84|5|1|10|0.9150|0.8650|0.9650|
|damage|linear|0|100|0|0|0.5000|0.5000|0.5000|
|distractor|shape|0|99|0|1|0.5000|0.4950|0.5050|
|distractor|linear|0|100|0|0|0.5000|0.5000|0.5000|

## Paired row uncertainty

Point estimate and descriptive 95% bootstrap intervals with the two renderings always resampled together. Constant outcomes give degenerate resamples. No certainty outside this draw follows. The remaining intervals and outputs are in the linked receipts.

|Condition|Method|Row recovery|Seam recovery|Wrong/called|Strict wins|Mid|
|---|---|---:|---:|---:|---:|---:|
|clean|shape|1.0000 [1.0000, 1.0000]|1.0000 [1.0000, 1.0000]|0.0000 [0.0000, 0.0000]|1.0000 [1.0000, 1.0000]|1.0000 [1.0000, 1.0000]|
|clean|linear|1.0000 [1.0000, 1.0000]|0.0576 [0.0439, 0.0718]|0.9424 [0.9282, 0.9561]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
|ordinary|shape|1.0000 [1.0000, 1.0000]|0.9895 [0.9724, 1.0000]|0.0029 [0.0000, 0.0089]|0.9900 [0.9700, 1.0000]|0.9950 [0.9850, 1.0000]|
|ordinary|linear|1.0000 [1.0000, 1.0000]|0.0215 [0.0134, 0.0300]|0.9785 [0.9700, 0.9866]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
|repeated|shape|1.0000 [1.0000, 1.0000]|0.9088 [0.8652, 0.9500]|0.0877 [0.0466, 0.1309]|0.8700 [0.8000, 0.9300]|0.9250 [0.8850, 0.9650]|
|repeated|linear|1.0000 [1.0000, 1.0000]|0.0235 [0.0138, 0.0336]|0.9765 [0.9664, 0.9862]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
|contact|shape|0.9900 [0.9700, 1.0000]|0.9674 [0.9440, 0.9848]|0.0261 [0.0096, 0.0496]|1.0000 [1.0000, 1.0000]|1.0000 [1.0000, 1.0000]|
|contact|linear|0.9900 [0.9700, 1.0000]|0.1041 [0.0785, 0.1304]|0.8959 [0.8696, 0.9215]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
|damage|shape|1.0000 [1.0000, 1.0000]|0.7908 [0.7788, 0.8016]|0.1036 [0.0825, 0.1255]|0.8400 [0.7700, 0.9100]|0.9150 [0.8750, 0.9500]|
|damage|linear|1.0000 [1.0000, 1.0000]|0.0396 [0.0265, 0.0538]|0.9604 [0.9462, 0.9735]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
|distractor|shape|0.9900 [0.9700, 1.0000]|0.9894 [0.9700, 1.0000]|0.0067 [0.0000, 0.0186]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
|distractor|linear|0.9900 [0.9700, 1.0000]|0.0307 [0.0203, 0.0423]|0.9693 [0.9577, 0.9797]|0.0000 [0.0000, 0.0000]|0.5000 [0.5000, 0.5000]|
