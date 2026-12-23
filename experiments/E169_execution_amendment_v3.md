_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E169 execution amendment v3: frozen evaluation after storage replacement

The user reports replacing the physical storage, copying VoynichAI, and retaining D: as the project drive on2026-10-03. A read-only volume-extents query shows D: on disks0/1,two500GBSSD devices; the former1TBdevice is now disk2/E:. An old13:06disk154event refers to that old device and predates resume. No new disk154/NTFS140events were seen during initial resumed checks. GenericHealthy status is not a durability guarantee.

The copied-project audit checks11,293unique prior/preservation/cache paths. Seven copied paths mismatch their recorded hashes; every exact original is recoverable from localGit. Preserve all seven mismatching copies and their hashes under logs/storage_resume_2026_10_03/mismatching_copy before restoring the exact expected Gitblob. Recheck all11,293paths and all11,125prior sealedpaths. The cause/date of these mismatches is unknown; no source version, model, target or scientific rule is changed.

Before inference, independently reconstruct the460resumed training rounds/117,760unique updates, all24v2saved checkpoints/fullAdamstate/sampling/rasters and scalar source features. Store a separately versioned prefix validation; preserve oldv1prefix and partialv2files. Verify the round600endpoint SHA1ef68ef8c55b12c526c243a4041882512bc06057ab45d5095fe80ed14e5bdf70. The existing140roundprefix accounts for35,840otherunique updates; scientifictotal153,600,38,400stepsperarm.

Register distinct results/E169/v3 frozen inference from that exact600roundcheckpoint. Zero modelupdates. Recompute all1,376original cases with unchanged92FITtargets/features/fourarms/coarse-finearchitectures/greedy-beam32decoders/64oldbackgrounds/16seed169000Gaussianconstructions and unchangedpredictions/margins. Preserve319original completev2records and rawhash. Independently compare everyold record to its correspondingv3record; only elapsed-time metadata,if present,may differ. No source,noise case or output may be discarded or selected. The originalpartial is never scientificcompletion.

Pin allinput/code/protocol hashes before inference. Independent output verification rechecks scalar source features,prospective/background rasters,all1,376transcripts/48metrics/8macros/graphprobabilities/beam lowerbounds,319prefixidentity and originalpredictions. Bind the completedtraining-prefix validation and verifier hashes into finalvalidation. Preserve fullv1/v2checkpoint/failedbytes in finalseal plus recoverylog/copies. Any incomplete execution remainsincomplete; no olddriver rerun or resultoverwrite.

