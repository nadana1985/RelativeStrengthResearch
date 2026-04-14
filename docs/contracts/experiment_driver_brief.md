# Experiment Driver Brief
## Interval Movement vs Reference (BTC)

Status: AUTHORITATIVE  
Owner: ChatGPT (Driver)  
Executor: Antigravity (Coder)

---

## 1. Purpose

This experiment builds a **descriptive dashboard** to observe
**interval-bounded price movement** for multiple assets and a
reference asset (BTC).

The system must allow a **numeric threshold comparison** while
explicitly avoiding ranking, selection, or actionable interpretation.

---

## 2. Observation Interval

- The system shall accept a calendar-valid start date (T₁) and end date (T₂).
- No computation may occur unless the interval is valid.
- All calculations must be strictly bounded to [T₁, T₂].
- Data outside the interval must not influence results.

---

## 3. Movement Metric (Authoritative Definition)

For each asset, including BTC:

- Identify the **lowest traded price** within [T₁, T₂].
- Identify the **highest traded price** within [T₁, T₂].
- Compute **interval movement magnitude (%)** as the percent change
  between the interval low and interval high.
- Record:
  - Date/time of the interval low
  - Date/time of the interval high

Notes:
- The low may occur before or after the high.
- The final price at T₂ is irrelevant.
- The metric captures path extent, not outcome.

---

## 4. Reference Asset Handling (BTC)

- BTC shall be computed using the **same logic** as all other assets.
- BTC is displayed as **reference context only**.
- BTC must not be framed as:
  - a benchmark to beat
  - a target
  - a ranking anchor

---

## 5. Dashboard Structure (Fixed Order)

The dashboard must follow this exact sequence:

1. Observation interval selection
2. BTC reference context (facts only)
3. Unordered altcoin movement table
4. Numeric movement threshold filter
5. Filter result (count + asset identifiers)

Steps must not be merged or reordered.

---

## 6. Threshold Filter Rules

- The filter shall compare **numeric movement magnitude only**.
- The default threshold value may be prefilled using BTC’s movement.
- Assets must not be sorted by movement magnitude.
- Filter output shall show:
  - Count of assets exceeding the threshold
  - Asset identifiers only

---

## 7. Forbidden Behaviors and Language

The system must NOT:

- Use terms such as:
  beat, outperform, best, top, winner, leader
- Sort assets by movement magnitude
- Highlight or visually emphasize any asset
- Introduce trading, signal, or timing logic

---

## 8. Mandatory UI Guardrail Text

The following text must appear once in the UI:

> “All values are descriptive observations within the selected interval.
> Numeric filters do not imply ranking or preference.”

---

## 9. Acceptance Criteria

This experiment is accepted only if:

- BTC and altcoins are treated identically
- Interval movement is computed strictly from interval low and high
- Output language remains descriptive
- No ranking or signal leakage is present

Failure of any item above invalidates the experiment.
