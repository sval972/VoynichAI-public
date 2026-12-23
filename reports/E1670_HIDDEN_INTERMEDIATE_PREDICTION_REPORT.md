# E1670 — Two edits reach more unseen spellings, and no rule wins overall

## In plain language

Each model was given a word's length and first and last signs.
The inside had to be predicted from a donor stock that omitted
the entire manuscript fold containing the target. The rules
could edit one donor once, edit it twice through an unseen
intermediate, or splice parts from two donors. Each rule used
the same baseline and the same extra probability.

Splicing scored best across all admitted words in both
transcriptions. On unfamiliar spellings, two edits reached
199 ZL and 496 IT words for which one edit from the stock
was impossible. The score advantage for two edits over one
was clear in IT but uncertain in ZL. No rule met the full
winner criterion. A rule may score well simply by giving
more probability to any known word. The next study will
separate that effect from choosing the right word within
known and unfamiliar spellings.

## Frozen evidence

UNRESOLVED_HIDDEN_INTERMEDIATE, AUDIT_PASS 5.551e−16.
Freeze eaf1f73d264a94c93740792baa0b5f998ccfde89.
All support gates pass. ZL admits 3,047 words in 43 groups
and 816 novel in 41. IT admits 7,704 in 45 and 1,850
novel in 45.

All-word SPLICE minus EDIT2 is +.45457 [+.29910,+.61650]
ZL and +.18374 [+.10828,+.26278] IT. Novel EDIT2 minus
EDIT1 is −.09028 [−.24837,+.08493] ZL and +.13595
[+.01408,+.26994] IT. Novel EDIT2 minus SPLICE is
+.09227 [−.24990,+.42908] and +.53753 [+.33608,+.74909].
All active laws beat BASE in both reported cohorts and
views at the frozen margin, while none beats all rivals.

Of 344 ZL and 863 IT novel words with no one-edit donor,
EDIT2 assigns positive active mass to 199 and 496.
SPLICE reaches 14 and 39. These are support counts,
with score evidence reported separately. The conditioning
supplies length, role and literal endpoints. The model
does not recover physical signs or meanings.

Two exact E008 derived TRAIN passes consumed and closed.
Both phases under 5.5 s and 207 MB. Two original owned
failures are retained. A line break caused an import
error, and the first full fixture exceeded the output cap
with duplicate score storage. Both were fixed before the
native freeze. The final format stores every occurrence
with a pointer to its exact probability entry. No raw,
protected, image, outside data or native retry.
