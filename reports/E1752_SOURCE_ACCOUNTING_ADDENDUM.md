# E1752 source-accounting addendum

During preparation of E1762 we found that E1752 included its
E1751 parameter receipt among the files hashed by preflight.
The original E1752 phase journals and closure count the two
parsed parameter reads, one per phase. Each phase also read
that same authored local receipt once solely to verify the
binding checksum before opening its journal. Preparation
computed the checksum for source identity and again for
registration. These checksum-only reads did not parse the
receipt, access protected material or change the estimates.

The original report, result files, registration and closure
remain preserved. This addendum records the unjournaled
checksum reads as a source-accounting deviation. E1753
already excludes both of its TRAIN payload paths from
preflight binding hashes. E1762 also excludes both payloads
and validates each digest only on its journaled phase read.
Its single preparation checksum is documented separately.

[Original E1752 report](E1752_FROZEN_NEIGHBOR_GENERATION_REPORT.md)
and [registration](../data/metadata/E1752_registration.json).
