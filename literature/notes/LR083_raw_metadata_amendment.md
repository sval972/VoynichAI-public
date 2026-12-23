# LR083 prospective catalogue delivery amendment

The two fixed queries returned Penn manuscript/source identifiers and the
existing catalogue URLs. Two ordinary web-reader opens then timed out; both
complete returned errors are retained. No readable catalogue body or image has
been admitted. Remaining web opens/finds are closed without use.

Before any direct HTTP request, add a delivery-only stage for exactly the two
source-derived institutional HTML URLs already opened: the collection index
and LJS46 catalogue. Verified TLS, one request per URL, timeout60s, <=5MiB per
body, <=10MiB total, at most3redirect hops. Preserve every body/HTTP failure,
headers/status/resolvedURL/time/SHA256. Partial over-cap bodies remain explicitly
quarantined. No retry, authentication, alternate host, installation or images.
This does not change the scientific qualification gates or imply an association.

Only HTML/catalogue metadata may be parsed. Candidate links found in acquired
index may be recorded, but further item retrieval requires a separate frozen
selection within a new phase. All old/current web failures and original scope
remain unchanged. Known sandbox WinError10013 from LR080 may be avoided by
requesting permission review for this exact first delivery; no manufactured
denied retry. No new protected text or user-visible publication/contact.
