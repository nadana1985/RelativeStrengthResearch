# Layer 5 – Invariants

1. Must not modify Layer 2.6 data.
2. Must not modify Layer 2.7 data.
3. Must not recompute CTLE raw logic.
4. Ranking must be performed per-date only.
5. Percentile method must use rank(method="min").
6. Percentile formula must be (rank-1)/(n-1)*100.
7. If n == 1, percentile must equal 50.
8. Regime weight table must remain immutable.
9. Identical input must produce identical output.
10. Sparse dates must not cause ranking failure.
11. No forward-looking data.
12. No cross-date smoothing.
13. Universe expansion must not alter historical dominance scores for unchanged subset.
