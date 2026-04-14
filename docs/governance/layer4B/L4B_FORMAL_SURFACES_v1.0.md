# L4B_FORMAL_SURFACES_v1.0

## 1. PERCENTILE SURFACE
The percentile surface is formally defined as:
```text
P_i = (count_below_i / N) * 100
```

## 2. RANK SURFACE
The rank surface is formally defined as:
```text
rank_i = position in stable_sorted_list
```

## 3. CTLE COMPOSITE
The CTLE composite (if applicable) is defined as:
```text
CTLE_i = w1*M1_i + w2*M2_i + ...
```

### Constraints:
- Weights must be fixed and versioned.
- No dynamic weighting.
- No volatility scaling.
- No rolling smoothing.
- No centered normalization.

## 4. EXPLICIT TIE-BREAKING RULE
If two assets have the same score, they must be ranked deterministically by their string identifier.
```text
If CTLE_i == CTLE_j:
  rank by asset_id ascending (string comparison).
```
