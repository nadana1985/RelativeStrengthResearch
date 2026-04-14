L2_7_METRIC_FORMAL_SURFACES_v1.1

Layer: METRIC_OUTPUT_L2_7
Tier: 2 — Interpretive Structural Layer
Resolution: Weekly
Numeric Precision: float64 (IEEE 754 only)
Freeze-Bound: Yes
Recursive: No
Path-Dependent: Yes (via L2.6)
Governance State: Transitional (Binding upon Active)

0. PURPOSE

This document defines the explicit mathematical surfaces for:

compression_score

strength_score

exhaustion_score

quality_score

Layer 2.7 evaluates structural quality.
It does not define structure.

All surfaces must:

Use only data ≤ t

Respect regime boundaries

Be deterministic

Declare accumulator policy

Declare initialization baseline

Be freeze-stable

1. NOTATION

Let:

𝑡
t = weekly index

𝑆
𝑡
S
t
	​

 = structural_state at t

𝐻
𝑡
,
𝐿
𝑡
,
𝐶
𝑡
H
t
	​

,L
t
	​

,C
t
	​

 = weekly high, low, close

𝑆
𝐻
𝑡
SH
t
	​

 = most recent confirmed swing high at or before t

𝑆
𝐿
𝑡
SL
t
	​

 = most recent confirmed swing low at or before t

𝑅
𝑡
=
𝐻
𝑡
−
𝐿
𝑡
R
t
	​

=H
t
	​

−L
t
	​

 = weekly range

Δ
𝐶
𝑡
=
𝐶
𝑡
−
𝐶
𝑡
−
1
ΔC
t
	​

=C
t
	​

−C
t−1
	​


All swing references must use confirmed swing flags from L2.6.

No future confirmation permitted.

2. COMPRESSION SCORE
2.1 Accumulator Policy

REGIME_SCOPED

Resets when structural_state changes.

2.2 Definition

Define:

𝑅
‾
𝑡
=
1
𝑁
∑
𝑖
=
𝑡
−
𝑁
+
1
𝑡
𝑅
𝑖
R
t
	​

=
N
1
	​

i=t−N+1
∑
t
	​

R
i
	​


Where:

N is fixed, backward-looking window

N must be declared in configuration governance

No centered window allowed

Compression surface:

𝑐
𝑜
𝑚
𝑝
𝑟
𝑒
𝑠
𝑠
𝑖
𝑜
𝑛
𝑡
=
𝑅
‾
𝑡
𝑅
𝑡
compression
t
	​

=
R
t
	​

R
t
	​

	​


Interpretation:

Higher value → current bar is compressed relative to recent regime range.

Lower value → expansion.

2.3 Initialization

For first N-1 bars in regime:

compression_t = 0.0

Explicit baseline.

2.4 Freeze Compliance

Window must not extend beyond freeze index.

Prefix determinism required.

3. STRENGTH SCORE
3.1 Accumulator Policy

REGIME_SCOPED

Resets at regime boundary.

3.2 Definition

Let:

𝐷
𝑡
=
{
𝐶
𝑡
−
𝑆
𝐿
𝑡
	
if Bull regime


𝑆
𝐻
𝑡
−
𝐶
𝑡
	
if Bear regime


0
	
otherwise
D
t
	​

=
⎩
⎨
⎧
	​

C
t
	​

−SL
t
	​

SH
t
	​

−C
t
	​

0
	​

if Bull regime
if Bear regime
otherwise
	​


Define structural displacement increment:

Δ
𝐷
𝑡
=
𝐷
𝑡
−
𝐷
𝑡
−
1
ΔD
t
	​

=D
t
	​

−D
t−1
	​


Strength surface:

𝑠
𝑡
𝑟
𝑒
𝑛
𝑔
𝑡
ℎ
𝑡
=
∑
𝑖
=
𝑟
𝑒
𝑔
𝑖
𝑚
𝑒
_
𝑠
𝑡
𝑎
𝑟
𝑡
𝑡
max
⁡
(
Δ
𝐷
𝑖
,
0
)
strength
t
	​

=
i=regime_start
∑
t
	​

max(ΔD
i
	​

,0)

Interpretation:

Accumulates positive structural expansion.

Ignores contraction inside regime.

3.3 Initialization

At regime start:

𝑠
𝑡
𝑟
𝑒
𝑛
𝑔
𝑡
ℎ
𝑡
=
0.0
strength
t
	​

=0.0

No inheritance across regimes.

4. EXHAUSTION SCORE
4.1 Accumulator Policy

CONTINUOUS (within regime only)

4.2 Definition

Define directional efficiency ratio:

𝐸
𝑡
=
∣
𝐶
𝑡
−
𝐶
𝑡
−
1
∣
𝑅
𝑡
E
t
	​

=
R
t
	​

∣C
t
	​

−C
t−1
	​

∣
	​


Define rolling structural slope decay:

𝑆
𝑙
𝑜
𝑝
𝑒
𝑡
=
𝐷
𝑡
−
𝐷
𝑡
−
1
Slope
t
	​

=D
t
	​

−D
t−1
	​


Exhaustion surface:

𝑒
𝑥
ℎ
𝑎
𝑢
𝑠
𝑡
𝑖
𝑜
𝑛
𝑡
=
1
1
+
∣
𝑆
𝑙
𝑜
𝑝
𝑒
𝑡
∣
exhaustion
t
	​

=
1+∣Slope
t
	​

∣
1
	​


Interpretation:

As structural slope approaches zero → exhaustion rises.

Strong slope → exhaustion low.

4.3 Constraints

Must not use future slope.

Must not detect reversal event.

5. BREAKOUT EFFICIENCY (INTERNAL COMPONENT)

Breakout efficiency contributes to quality_score but is not emitted separately.

At time t, if structural breach event confirmed:

𝐵
𝑡
=
∣
𝐶
𝑡
−
𝑝
𝑟
𝑖
𝑜
𝑟
_
𝑠
𝑡
𝑟
𝑢
𝑐
𝑡
𝑢
𝑟
𝑒
_
𝑙
𝑒
𝑣
𝑒
𝑙
∣
𝑅
‾
𝑡
B
t
	​

=
R
t
	​

∣C
t
	​

−prior_structure_level∣
	​


Else:

𝐵
𝑡
=
0
B
t
	​

=0

No future follow-through used.

If follow-through metric desired:

Must be recorded at t+k

Must not alter B_t

6. CONTINUATION CLEANLINESS (INTERNAL COMPONENT)
6.1 Accumulator Policy

CONTINUOUS within regime.

6.2 Definition

Define noise ratio:

𝑁
𝑜
𝑖
𝑠
𝑒
𝑡
=
∣
𝐶
𝑡
−
𝐶
𝑡
−
1
∣
𝑅
𝑡
Noise
t
	​

=
R
t
	​

∣C
t
	​

−C
t−1
	​

∣
	​


Clean incremental update:

𝑐
𝑙
𝑒
𝑎
𝑛
𝑙
𝑖
𝑛
𝑒
𝑠
𝑠
𝑡
=
𝑐
𝑙
𝑒
𝑎
𝑛
𝑙
𝑖
𝑛
𝑒
𝑠
𝑠
𝑡
−
1
+
(
1
−
𝑁
𝑜
𝑖
𝑠
𝑒
𝑡
)
cleanliness
t
	​

=cleanliness
t−1
	​

+(1−Noise
t
	​

)

Higher cleanliness → lower internal overlap.

No regime-wide normalization permitted.

7. QUALITY SCORE
7.1 Composition Law
𝑞
𝑢
𝑎
𝑙
𝑖
𝑡
𝑦
𝑡
=
𝑤
1
⋅
𝑓
(
𝑐
𝑜
𝑚
𝑝
𝑟
𝑒
𝑠
𝑠
𝑖
𝑜
𝑛
𝑡
)
+
𝑤
2
⋅
𝑓
(
𝑠
𝑡
𝑟
𝑒
𝑛
𝑔
𝑡
ℎ
𝑡
)
+
𝑤
3
⋅
𝑓
(
𝑒
𝑥
ℎ
𝑎
𝑢
𝑠
𝑡
𝑖
𝑜
𝑛
𝑡
)
+
𝑤
4
⋅
𝑓
(
𝑐
𝑙
𝑒
𝑎
𝑛
𝑙
𝑖
𝑛
𝑒
𝑠
𝑠
𝑡
)
quality
t
	​

=w
1
	​

⋅f(compression
t
	​

)+w
2
	​

⋅f(strength
t
	​

)+w
3
	​

⋅f(exhaustion
t
	​

)+w
4
	​

⋅f(cleanliness
t
	​

)

Where:

𝑤
𝑖
≥
0
w
i
	​

≥0

∑
𝑤
𝑖
=
1
∑w
i
	​

=1

f() must be deterministic scaling transform (e.g., linear normalization)

Scaling parameters must be versioned

7.2 Regime Conditioning

If regime inactive:

quality_t = 0.0

No carry-forward allowed.

8. NUMERIC CONSTRAINTS

float64 only

IEEE 754

No NaN

No Infinity

No implicit dtype casting

Deterministic reduction order

9. SENSITIVITY DECLARATION

For controlled 1-bar structural perturbation:

Must measure:

max
⁡
∣
𝑞
𝑢
𝑎
𝑙
𝑖
𝑡
𝑦
𝑡
𝑛
𝑒
𝑤
−
𝑞
𝑢
𝑎
𝑙
𝑖
𝑡
𝑦
𝑡
𝑏
𝑎
𝑠
𝑒
𝑙
𝑖
𝑛
𝑒
∣
max∣quality
t
new
	​

−quality
t
baseline
	​

∣

This bound must be:

Declared in L2_7_SENSITIVITY_BOUND_REGISTRY_v1.0

Versioned

Auditable

Masking upstream cascade prohibited.

10. FREEZE DISCIPLINE

For freeze timestamp F:

For all t ≤ F:

Surfaces must remain bitwise identical

No window may cross freeze boundary

Accumulators truncate cleanly

Prefix SHA test mandatory.

11. ECONOMIC DECLARATION

Each metric carries economic interpretation:

Compression → structural energy build-up

Strength → regime expansion persistence

Exhaustion → structural slope decay

Cleanliness → regime progression clarity

Quality → composite structural health

Changes to economic interpretation require:

Version increment

Economic continuity declaration

12. VERSIONING

Major version required if:

Any formula changes

Any window size changes

Any accumulator policy changes

Any scaling transform changes

Weight mapping changes

Minor version allowed for documentation clarification only.

FINAL ASSERTION

Layer 2.7 mathematical surfaces are:

Forward-causal

Freeze-stable

Regime-conditioned

Non-smoothing

Non-centered

Cross-asset isolated

Deterministic

Economically interpretable

They evaluate structure.

They do not define it.

They are subordinate to L2.6 structural authority.