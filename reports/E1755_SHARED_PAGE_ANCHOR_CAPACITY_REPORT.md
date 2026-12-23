# E1755 — Shared page anchors require different settings across views

## In plain language

We tested a page model that gives words a chance to repeat
a favored spelling. It preserves the original spelling
probabilities. Roles can share the favored spelling on a
page, or draw separate favored spellings. Sharing raises
the match rate between roles. Either choice raises the
match rate within a role.

A single shared anchor can reproduce the IT rates. The
ZL averages need some separate role anchors. Even then,
ZL's result depends on which physical groups are included.
There is no setting that reproduces both full views at the
frozen tolerance. Next compare only exactly aligned slots
and a common familiar vocabulary to see whether the
difference survives those controls.

## Conditional rate evidence

SEPARATE_VIEWS_ONLY. Both views have sufficient same-role
and cross-role pairs and exact matches. The maximum possible
anchor draw probability was .28485. The admissible full-view
regions use v for squared anchor rate and u for the same
quantity times the shared-page chance.

| Panel | Shared only | Mixed u | Mixed v |
| --- | --- | ---: | ---: |
| ZL full | Infeasible | .01091–.01505 | .01730–.02143 |
| IT full | Feasible | .01033–.01445 | .01054–.01466 |
| ZL with every one-group deletion | Infeasible | Infeasible | Infeasible |
| IT with every one-group deletion | Feasible | .01084–.01259 | .01107–.01304 |
| Both full views | Infeasible | Infeasible | Infeasible |

Independence and role-only anchors fail in each view.
The incompatibility comes from the same-role ranges,
which do not overlap at ±.002, rather than insufficient
available anchor mass. Same-role excess is .01873 ZL and
.01223 IT. Cross-role excess is close at .01255/.01203.
Changing the tolerance by 1e−9 in either direction preserves
the decisions. These results concern supplied word classes,
familiarity and line roles in the specified model. They
neither identify actual favored spellings nor establish
independent language or semantic evidence.

The producer and auditor outputs are byte-identical.
Producer 9.82 s, auditor 22.22 s, both under 102 MB.
Two exact derived TRAIN passes closed. No protected access.
[Protocol](../experiments/E1755_SHARED_PAGE_ANCHOR_CAPACITY_PROTOCOL.md)
and closure.
