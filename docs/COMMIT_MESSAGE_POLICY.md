# Commit Message Policy — RelativeStrengthResearch

## Purpose

This document defines **mandatory commit message discipline** for this repository.

Commit messages are treated as **audit artifacts**, not casual notes.

Poor commit messages introduce:
- Hidden assumptions
- Undocumented scope changes
- Review ambiguity
- Contract drift

---

## Core Rule

**Every commit must answer exactly one question:  
“What changed, and under which contract authority?”**

If it cannot answer that clearly, it must not be committed.

---

## Mandatory Commit Message Structure

Every commit message must follow this format:

[TYPE] <short, factual description>

Contract: <contract_name.md or N/A>
Scope: <what changed, no interpretation>
Impact: <none | documentation-only | behavior-changing>


---

## Allowed Commit Types

- **SPEC** — Contract or specification changes
- **DOCS** — Documentation only (no behavior)
- **STRUCT** — Folder / file structure changes
- **IMPL** — Implementation of existing contracts
- **FIX** — Bug fix strictly within contract
- **BLOCK** — Commit that intentionally blocks progress (brakes, guards)

No other types are allowed.

---

## Examples (Correct)

[SPEC] Freeze metric definitions v1.0.0

Contract: metric_contract.md
Scope: Locked formulas and forbidden metrics
Impact: behavior-changing

[STRUCT] Add initial repository folder structure

Contract: CONTRACT_INDEX.md
Scope: Create contracts/ and docs/ directories
Impact: none

[DOCS] Add NO_CODE_YET enforcement file

Contract: NO_CODE_YET.md
Scope: Prevent premature implementation
Impact: none

[IMPL] Compute Return_ALT_BTC metric

Contract: metric_contract.md
Scope: Implement M2 exactly as specified
Impact: behavior-changing


---

## Forbidden Commit Messages

❌ “initial commit”  
❌ “cleanup”  
❌ “minor fixes”  
❌ “wip”  
❌ “refactor” (without scope)  
❌ “improvements”  

If a reviewer cannot understand the change **without opening the diff**, the commit message is invalid.

---

## Contract Authority Rule

- Any commit that affects behavior **must reference a contract**
- If no contract applies → commit is forbidden
- If a contract is unclear → STOP and escalate

---

## One-Change Rule

- One logical change per commit
- No mixed concerns
- No drive-by edits

If you change two things, make two commits.

---

## Enforcement Rule

Commits that violate this policy:
- Must not be merged
- Must be rewritten (rebase)
- Are considered process failures

---

## Final Discipline Rule

> **If you cannot name the contract that authorizes your change,  
you are not allowed to make the change.**

---

_Last updated: 2026-02-06_