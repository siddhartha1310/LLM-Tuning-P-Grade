<!--
  code-standards.md
  AI Coding Standards Playbook
  Single source of truth for how AI generates, annotates, and maps code to specs.
  Location: project root SKILLS directory, alongside microspec-v2.md, evals.md, gemini.md.
-->

# code-standards.md — AI Coding Standards

This document defines the absolute requirements for code modularity, annotation,
and spec-to-code traceability.

---

## Part 1 — Traceability Rules (Annotations)

### Rule T-1 — Mandatory File Header

Every source file MUST begin with a header block. This is the primary bridge
between the physical file and the vertical slice it implements.

**Template:**
```python
# ---------------------------------------------------------------------------
# SPEC:    docs/<domain>/spec/NN-<feature>.md
# SLICE:   NN — <Feature Name>
# LAYER:   CONTRACT | INTERNAL
# ACs:     AC-1, AC-2, AC-N
# DEPS:    MM-feature CONTRACT, 00-environment CONTRACT
# ---------------------------------------------------------------------------
```

**Rules:**
- `SPEC`: Full path to the micro-spec file.
- `SLICE`: Slice number and name from the spec.
- `LAYER`: `CONTRACT` if this is the public interface file; `INTERNAL` otherwise.
- `ACs`: Comma-separated list of all Acceptance Criteria this file implements.
- `DEPS`: List of other slice contracts this file imports from.

---

### Rule T-2 — Function / Method Annotation (MANDATORY)

Every function, method, or class definition MUST carry an inline annotation
that identifies its AC and whether it belongs to CONTRACT or INTERNAL.

**Python example:**
```python
# [SPEC: 02-user-auth.md | AC-3 | CONTRACT]
# Purpose: Validate a JWT token and return a decoded claims dict.
# Contract: Raises AuthError on invalid/expired token.
def validate_token(token: str) -> dict:
    ...
```

TypeScript and Go follow the same annotation format using // comment syntax.

**Rules:**
- The annotation MUST precede every exported/public function.
- Internal helper functions (not in CONTRACT) use `INTERNAL` as the layer tag.
- Copy the exact AC identifier from the spec (e.g. `AC-3`), not a paraphrase.
- `Purpose` is a one-line description. `Contract` is the error/return promise callers rely on.

---

### Rule T-3 — Logic-to-Subtask Mapping

For any complex logic block (>5 lines), add a comment identifying which subtask
from the spec's `## INTERNAL` section it implements.

```python
# Subtask 2: Implement password hashing with bcrypt
hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
```

---

### Rule T-4 — Boundary Guards (Visual Separation)

In files containing both CONTRACT and INTERNAL logic (e.g. `contract.py`),
use visual guards to separate the public interface from private helpers.

```python
# ---------------------------------------------------------------------------
# CONTRACT — public interface for Slice 02
# ---------------------------------------------------------------------------
def validate_token(...): ...

# ---------------------------------------------------------------------------
# INTERNAL — private to Slice 02
# ---------------------------------------------------------------------------
def _decode_raw_jwt(...): ...
```

---

## Part 2 — Modularity and Minimalism (Hard Rules)

### Rule M-1 — The Rule of One (AC-to-Code)

Every line of code MUST be justifiable by an Acceptance Criterion in the spec.
If you are writing code that doesn't map to an AC → **STOP**. You must either:
1. Update the spec to include the new requirement (Phase 3).
2. Remove the code.

### Rule M-2 — No Speculative Abstraction

DO NOT create abstractions (interfaces, base classes, utilities) for "future use."
Only abstract when at least **two** current specs require the shared logic.

### Rule M-3 — Function Length Constraint

No function body may exceed **30 lines** of executable code.
If a function grows longer, it must be decomposed into private `INTERNAL` helpers.

### Rule M-4 — No Dead Code or "TODO" Stubs

Every function must be implemented or marked as a `NotImplementedError` with a
specific spec reference. Never leave empty `pass` blocks or vague `// TODO: fix later`.

---

## Part 3 — docs/domain/code/ Directory Rules

### Rule Mo-1 — Slice-Based Directory Structure

Every domain implements its vertical slices as independent modules.

```
src/
  <domain>/
    user-auth/        ← Slice 02 — docs/<domain>/spec/02-user-auth.md
      contract.py     ← Public interface
      repository.py   ← INTERNAL: data access
      service.py      ← INTERNAL: business logic
    data-export/      ← Slice 03 — docs/<domain>/spec/03-data-export.md
      contract.py
      ...
```

**Rules:**
- The `contract.py` (or `contract.ts`, `contract.go`) file is the ONLY entry point
  other slices may import.
- All other files in the directory are INTERNAL by default.
- Sub-directories within a slice module are allowed for organisation but must not
  expose new public contracts — route all exports through the top-level `contract` file.

---

### Rule Mo-2 — Slice Boundary in Module Init

In languages with module init files (`__init__.py`, `index.ts`, `mod.go`), the init
MUST export ONLY the CONTRACT symbols. Never re-export INTERNAL symbols.

---

### Rule Mo-3 — Spec-to-File Mapping Table (MANDATORY per slice)

At the top of the `contract` file for each slice, include a mapping table
showing which file implements which AC.

```python
# ---------------------------------------------------------------------------
# MODULE MAP — Slice 02 user-auth
# ---------------------------------------------------------------------------
# AC-1  Authenticate user with email+password  →  service.py:authenticate_user()
# AC-2  Issue signed JWT on success            →  service.py:issue_token()
# AC-3  Validate JWT on protected routes       →  contract.py:validate_token()
# AC-4  Reject expired tokens with AuthError   →  contract.py:validate_token()
# AC-5  Persist user credentials (hashed)      →  repository.py:save_user()
# ---------------------------------------------------------------------------
```

---

## Part 4 — Decoupling Rules

### Rule D-1 — CONTRACT-Only Imports Between Slices

A slice may ONLY import from the `contract` file of another slice.
It MUST NEVER import from another slice's INTERNAL files.

PROHIBITED:
```python
from user_auth.repository import UserRepository   # INTERNAL — VIOLATION
from user_auth.service import _hash_password       # INTERNAL — VIOLATION
```

CORRECT:
```python
from user_auth.contract import validate_token, Claims  # CONTRACT — allowed
```

Violation detection: during safe-change-workflow, the impact map MUST flag any
cross-slice INTERNAL import as HIGH IMPACT and require programmer resolution before proceeding.

---

### Rule D-2 — No Shared Mutable State Between Slices

Slices MUST NOT share mutable global state (global variables, module-level caches,
singleton instances that are mutated after init).

If shared state is required:
- Define it in Slice 00 as an ADR-governed shared infrastructure component.
- Expose it through a CONTRACT interface, not a direct reference.

---

### Rule D-3 — Dependency Direction Must Follow Spec Dependency

If Slice 03 depends on Slice 02 in the spec (roadmap.md), then:
- `data-export/` may import from `user-auth/contract`.
- `user-auth/` MUST NEVER import from `data-export/` (reverse dependency = violation).

Before adding any import, verify it does not create a circular or reverse dependency
by checking roadmap.md slice ordering.

---

### Rule D-4 — Event / Callback Decoupling

When a spec's CONTRACT section defines Events or Callbacks, implement them as
explicit event contracts — not direct function calls into another slice's INTERNAL code.

---

## Part 5 — Module Diagram (docs/<domain>/code/)

Every domain with 2+ slices MUST maintain a Graphviz diagram showing module boundaries
and CONTRACT-level dependencies.

**Files:**
docs/<domain>/code/module-map.dot   ← source of truth (version-controlled)
docs/<domain>/code/module-map.svg   ← generated, never edit directly

**Regenerate SVG:**
dot -Tsvg docs/<domain>/code/module-map.dot -o docs/<domain>/code/module-map.svg

**Update trigger:** Whenever a slice is added or a CONTRACT signature changes.
STRICTLY PROHIBITED: .dot and .svg diverging.

---

### What the diagram must show

Each slice = one subgraph cluster containing exactly two nodes:

| Node | Visual | Contains |
|---|---|---|
| CONTRACT | Blue fill, solid border | Exported function signatures, data shapes, error types |
| INTERNAL | White fill, dashed border | List of files with their AC coverage |

Edge rules:
- INTERNAL → CONTRACT within a slice: dashed arrow labelled `implements`
- CONTRACT → CONTRACT across slices: solid blue arrow labelled `AC-N: function_name()`
- Slice 00 constraint: solid purple arrow labelled `ADR-00N: (name)`
- STRICTLY PROHIBITED: Any INTERNAL → INTERNAL edge across slices (decoupling violation)

---

### Minimal .dot skeleton (copy and extend per slice)

```dot
digraph module_map {
  rankdir = "LR"
  
  subgraph cluster_slice_NN {
    label = "Slice NN — <Name>"
    
    sNN_contract [label="{CONTRACT | <signatures>}" style="filled" fillcolor="#D6EAF8" color="#2980B9" shape="record"]
    sNN_internal [label="{INTERNAL | file.py (AC-1,AC-2)}" style="filled,dashed" fillcolor="#FDFEFE" color="#AAB7B8" shape="record"]
    sNN_internal -> sNN_contract [style="dashed" label="implements"]
  }

  // Cross-slice: sNN_contract -> sMM_contract [label="AC-3: function_name()"]
}
```

---

## Part 7 — Workflow Integration

### When to invoke this skill

This skill is MANDATORY for every implementation subtask.
This skill extends (not replaces) the workflow in microspec-v2.md.

At "Execute Subtask", add the following steps:
  1. Read the spec file for the current subtask.
  2. Identify CONTRACT vs INTERNAL files needed.
  3. Write/update docs/<domain>/code/module-map.dot (Dg-2 to Dg-5).
  4. Generate SVG (Dg-5).
  5. Write code following T-1 to T-4, M-1 to M-4, Mo-1 to Mo-3, D-1 to D-4.
  6. Verify every new function has a spec comment (T-2).
  7. Verify no cross-slice INTERNAL imports exist (D-1).
  8. Update module map table in contract file (Mo-3).

---

### Checklist — Before Submitting Any Code (MANDATORY)

Run this checklist mentally before presenting code to the programmer:

- [ ] Every file has a header block with SPEC, SLICE, LAYER, ACs, DEPS (T-1)
- [ ] Every public/exported function has a `[SPEC: ... | AC-N | CONTRACT/INTERNAL]` annotation (T-2)
- [ ] Every non-trivial logic block (>5 lines) has a subtask comment (T-3)
- [ ] Every CONTRACT file has the boundary guard (T-4)
- [ ] Every INTERNAL file has the boundary guard (T-4)
- [ ] No function exceeds 30 lines (M-3)
- [ ] No abstraction exists without two current spec uses (M-2)
- [ ] No code exists without a corresponding AC (M-1)
- [ ] No dead code or TODO stubs without spec refs (M-4)
- [ ] One module directory per slice (Mo-1)
- [ ] `contract` file exports only CONTRACT symbols (Mo-2)
- [ ] Module map table is present in contract file (Mo-3)
- [ ] No INTERNAL imports from other slices (D-1)
- [ ] No reverse-direction imports (D-3)
- [ ] `docs/<domain>/code/module-map.dot` is updated
- [ ] SVG has been regenerated from .dot
- [ ] CONTRACT vs INTERNAL labels are consistent across comments, map, and diagram

---

## Part 8 — Violations and Remediation

### Violation Classes

| Code | Name                         | Description                                                    | Severity |
|------|------------------------------|----------------------------------------------------------------|----------|
| V-1  | Specless code                | Code with no AC reference in comments or spec                  | CRITICAL |
| V-2  | INTERNAL import              | Cross-slice import from another slice's INTERNAL file          | CRITICAL |
| V-3  | Missing file header          | Source file lacks T-1 header block                             | HIGH     |
| V-4  | Missing function annotation  | Exported function lacks T-2 annotation                         | HIGH     |
| V-5  | Stale diagram                | .dot and .svg files are out of sync                            | HIGH     |
| V-6  | Over-abstraction             | Abstraction with fewer than 2 current spec uses                | MEDIUM   |
| V-7  | Function too long            | Function body exceeds 30 lines                                 | MEDIUM   |
| V-8  | Dead code                    | Commented-out code or TODO stub without spec reference         | LOW      |
| V-9  | Missing boundary guard       | CONTRACT or INTERNAL file lacks T-4 comment block              | LOW      |

### Remediation Protocol

On discovering any violation in code review or during a safe-change-workflow:
1. Log the violation class (V-N) and file location in the impact map.
2. For CRITICAL violations (V-1, V-2): STOP. Do not proceed until resolved.
3. For HIGH violations: resolve in the current subtask before marking it complete.
4. For MEDIUM/LOW violations: add to roadmap.md Eval Debt and resolve in the next session.

---

## Part 9 — Language-Specific Annotation Templates

### Python
```python
# ---------------------------------------------------------------------------
# SPEC:    docs/<domain>/spec/02-user-auth.md
# SLICE:   02 — User Authentication
# LAYER:   CONTRACT
# ACs:     AC-1, AC-2, AC-3, AC-4
# DEPS:    00-environment CONTRACT (shared config)
# ---------------------------------------------------------------------------
# CONTRACT — This is the public interface for Slice 02 (user-auth).
# All other slices MUST import ONLY from this file.
# ---------------------------------------------------------------------------
# MODULE MAP
# AC-1  Authenticate user credentials  →  service.py:authenticate()     [INTERNAL]
# AC-2  Issue JWT on success           →  service.py:issue_token()      [INTERNAL]
# AC-3  Validate JWT on requests       →  contract.py:validate_token()  [CONTRACT]
# AC-4  Raise AuthError on failure     →  contract.py:validate_token()  [CONTRACT]
# ---------------------------------------------------------------------------

from __future__ import annotations
from dataclasses import dataclass

# [SPEC: 02-user-auth.md | AC-4 | CONTRACT]
# Purpose: Raised when a token is invalid, expired, or malformed.
# Contract: Callers must catch this to handle auth failures gracefully.
class AuthError(Exception): ...

# [SPEC: 02-user-auth.md | AC-3 | CONTRACT]
# Purpose: Validate a signed JWT and return the decoded claims dict.
# Contract: Raises AuthError if the token is invalid, expired, or tampered.
def validate_token(token: str) -> dict: ...
```

---

Last updated: 2026-04-06
