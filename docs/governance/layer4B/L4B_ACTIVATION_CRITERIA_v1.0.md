# L4B_ACTIVATION_CRITERIA_v1.0

## 1. ACTIVATION CRITERIA
L4B can only become ACTIVE if all of the following conditions are strictly met:

- [ ] Determinism matrix passes (multi-thread)
- [ ] Freeze prefix stable
- [ ] Rank stable under append
- [ ] Sensitivity registry validated
- [ ] Cross-section input hash stable
- [ ] No OS-dependent ordering variance

**No manual override allowed.**

## 2. PROHIBITIONS
- No implicit sorting.
- No `pandas.rank()`.
- No floating rounding to mask tie.
- No percentile smoothing.
- No cross-run nondeterministic iteration.
- No dynamic universe resizing retroactively.
- No re-normalization across freeze boundary.

**Authority precedes execution.**
**Cross-sectional determinism is binding law.**
**No silent rank instability permitted.**
