# safe-change-workflow.md — Safe Code Change Workflow

**TRIGGER:** MANDATORY for any modification to existing code.
NOT required for net-new code with no existing callers.

---

## Toolchain

| Language   | Use                                      |
|------------|------------------------------------------|
| TypeScript | `tsc --noEmit` + `rg "<symbol>"`         |
| Python     | `pyright` + `rg "<symbol>"`              |
| Go         | `gopls` + `rg "<symbol>"`                |
| Any        | `rg "<symbol>"` (minimum baseline)       |

Prefer LSP "Find All References" when available.
Never use ctags — it finds definitions only, not usages. Silent misses = false safety.

---

## Phase 1 — Understand Before Touching

### Step 1.1 — Define Change Scope
List every file, function, type, and interface being touched.
If scope is unclear or too large → ask programmer to narrow it first.

```
Change Scope — <task name>
Files: <file> — <what changes>
Symbols: <comma-separated list>
```

### Step 1.2 — Find All References
For every symbol in scope, find all: call sites, imports/re-exports,
type references, interface implementations, config/API usages.
Never rely on memory or assumptions.

### Step 1.3 — Build Impact Map
Save to: `docs/<domain>/impact/<task>-impact-map.md`

```markdown
# Impact Map — <task name>
Date: YYYY-MM-DD
Change scope: <brief description>

## Symbols in Scope
- <symbol> in <file>

## HIGH IMPACT
- <file>:line — <symbol, how used>

## MEDIUM IMPACT
- <file>:line — <symbol, how used>

## LOW IMPACT
- <file>:line — <symbol, how used>

## CONTRACTS AFFECTED
List any CONTRACT layer files (contract.py/ts/go) in scope.
Any change to a CONTRACT file = breaking change → update roadmap.md first.

- <file>:line — <description>

## UNUSED SYMBOLS
- <symbol> — confirmed unused: yes / no

## Resolution (fill after change is complete)
Date: | Outcome: | Regressions:
```

**Impact Classification:**

| Level  | Criteria                                                                 |
|--------|--------------------------------------------------------------------------|
| HIGH   | CONTRACT layer files, shared modules, public APIs, auth, payments, data pipelines |
| MEDIUM | Single feature domain, non-critical path                                 |
| LOW    | Test files, config, isolated utilities with no downstream callers        |
| UNUSED | Zero references anywhere                                                 |

> Any cross-slice INTERNAL import found = CRITICAL violation (V-2 per code-standards.md). STOP immediately.

Present impact map to programmer. WAIT for acknowledgement before proceeding.

### Step 1.4 — Snapshot Baseline
Save to: `docs/<domain>/impact/<task>-baseline.md`

```markdown
# Baseline Snapshot — <task name>
Date: YYYY-MM-DD

## Current Behavior
<what the affected code currently does>

## Eval Status
Existing evals passing: Y / N
Eval files in scope: <file> — <pass/fail count>

## Known Side Effects
<list or "none">

## Post-Change Comparison (fill after change)
Behavior preserved: yes / no
Intentional changes: <description or "none">
```

---

## Phase 2 — Plan the Change

### Step 2.1 — Present Change Proposal

```
Change Proposal — <task name>
What: <description> | Why: <reason>
HIGH: <count> files | MEDIUM: <count> | LOW: <count>
Contracts affected: yes / no
Risks: <list>
Proposed evals: <list targeting which ACs>
Approach: <narrowest safe change description>

Do you approve?
```

WAIT for approval. Do NOT write any changed code without explicit confirmation.

### Step 2.2 — Generate Targeted Evals
- HIGH + MEDIUM → generate/update evals in `docs/<domain>/evals/`
- Evals must test behavioral contracts — not implementation details
- Tag all new evals @status: wip until change is complete and verified
- LOW → verify existing evals cover them. If not, flag to programmer
- UNUSED → no evals needed. Use Unused Symbol Protocol below

### Step 2.3 — Stop and Ask (MANDATORY)
Stop immediately and ask programmer if ANY of these are true:
- More than 3 HIGH impact files
- A CONTRACT layer file or its exported signatures are changing
- A public API, webhook, or external contract is affected
- A database schema, migration, or ORM model is involved
- Change scope touches more than 2 domains
- You are unsure how a dependent file uses a symbol in scope
- Baseline evals are already failing before the change

---

## Phase 3 — Execute the Change

### Step 3.1 — Execution Rules
- Narrowest possible change — no unrelated refactoring in the same pass
- CONTRACT changes: update interface first → implementations → callers (in that order)
- Multiple files: one file at a time, verify after each

### Step 3.2 — Run Targeted Evals
Run only the evals generated in Phase 2.
If any fail → STOP. Fix before running the full suite.

### Step 3.3 — Run Full Suite
After targeted evals pass, run the full suite.
Any previously passing eval that now fails = regression. STOP immediately:

```
Regression Detected:
Eval: <file> | AC: <which criterion>
Before: PASS | After: FAIL
Likely cause: <description>
```
Do not proceed until programmer reviews.

### Step 3.4 — Update Baseline
Fill in Post-Change Comparison section in the baseline file.
Document all intentional behavioral changes explicitly.

---

## Phase 4 — Validate & Document

Mark change complete only when ALL are confirmed:
- [ ] All HIGH + MEDIUM impact evals pass
- [ ] Full suite passes
- [ ] Baseline behavior preserved (or intentional change documented)
- [ ] Programmer has confirmed the change is acceptable

### CHANGE_LOG.md Entry (must include):
Task name, what changed, impact level, number of files affected,
any contracts modified, link to impact map.

### Eval & Spec Hygiene
- Contracts changed → flag all linked evals as @status: deprecated
- New behavior introduced → update linked spec AC, re-present for approval
- Update roadmap.md Eval Debt for any deprecated evals
- Fill ## Resolution in the impact map

---

## Unused Symbol Protocol

When a symbol in scope has zero references:
```
Symbol <name> has no callers or importers.
A — Safe to change (no eval needed, low risk)
B — Candidate for deletion
C — Used via dynamic import, reflection, or external consumer

Which is correct?
```

WAIT for programmer confirmation. Never delete without explicit instruction.
If B confirmed: note in impact map under ## UNUSED SYMBOLS with reason it is safe to remove.

---

*Last updated: 2026-04-06*
