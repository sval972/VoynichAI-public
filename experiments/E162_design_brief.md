_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E162: Matched continuation to test a larger optimization budget


Question: Do the same four arms improve enough with more updates, without changing frontend, capacity, examples, targets, nullrecipe, optimizer, decoding or sourceweights? Equal-source E161sampling gave only34-35real exposures/row in47rowgroup and55-56in29rowgroup, versus200in8rowgroups. Budget is a candidate explanation; no causal attribution beforetest.

Freeze a continuation from the immutable E161round200checkpoint, includingAdam moments/steps. Advance deterministic sampler throughfirst200rounds without weightupdates, then runrounds201-600, same globalemptyoccurrence numbers and seeds. Finalround600 is the soleplanned evaluation endpoint; no outcome-selected checkpoint. Four sources eachhave4800cumulativepositive draws; allrowskept, paired/mispairedcyclicdonorsunchanged. Newupdates25600/arm/102400allarms; checkpoints every20roundsplusstop; trainingcap600seconds atcompletedround, evaluationcap600secondsaftercompletedoutput. Partialcompletionfailstheprimary.

All92FITlines plusunchanged64E156backgroundcases, greedy/beam32, fourarms=1248finaloutputs. Identical registeredcriteria: eachpaired_variedsourcebeam32CER<=.5andbelowmispaired_varied, paired_variednothingonall64syntheticcasesbothdecoders, fullbudgetcomplete. Also showmatchedround200-to600per-source/emptycounts; do notpresentmultiplebudgetsasindependenttrials. Preserveoverfitting/worseningifobserved. No injectionofthespecificfailednoise raster, thresholdtuningor newCALsource.

Need an explicit scientific continuation-state fixture: restoredparameters,moments/step match uninterrupted updates onminiaturemathematicalproblem; sampledstream/recipecontinuation matches uninterruptedstream. Independently reconstruct rounds201-600, all102400newupdates/checkpoints, everyoutput/probabilityaggregate and oldmodel/source pins. Expectedlivefit/eval10-20minutesCPUplusindependentreplay5-15minutes; artifacts<30MB. Notifyduration/storage/checkpointstopplan beforestart. NoGPU/Azure.

Afterverifiedresult, choosea separatelyfrozennew-sourceevaluationonlyifknown-script engineeringreadinessisadequate; otherwiseregisteronearchitecture/information-preservationdiagnostic onFIT. No sameCALrescue, finaltestexposureorsemanticclaim.
