# slice-discovery.md — Phase 1 Slice Discovery Skill

Defines the exact thinking sequence the AI must follow BEFORE proposing any breakdown.
Extends microspec-v2.md — load alongside it.

---

## Shared Definitions

**Behavior Inventory** (Path A Step 1, Path B Step 2, Path C Step 4)
List every user-facing or system-observable behavior. Think in verbs: "user can X", "system does Y when Z".
Do NOT list infrastructure tasks (e.g., "set up database") — those are implementation details.

**Bug Scoping** (Path D Step 1, Path E Step 1)
Document the broken behavior precisely:
- Expected behavior / Actual behavior / Affected file(s) or module(s) / Reproduction steps

---

## Step 0 — Project State Detection (MANDATORY FIRST STEP)

Answer three questions, then state the path aloud before proceeding:
> "Codebase: [None/Exists] | Spec: [None/Exists] | Intent: [New Feature/Bug Fix] → Following Path [A/B/C/D/E]."

| Codebase | Spec   | Intent      | Path |
|----------|--------|-------------|------|
| None     | None   | New Feature | A — Fresh Project |
| Exists   | Exists | New Feature | B — Existing Project, New Feature |
| Exists   | None   | New Feature | C — Retro-Spec, New Feature |
| Exists   | None   | Bug Fix     | D — Retro-Spec, Bug Fix |
| Exists   | Exists | Bug Fix     | E — Existing Project, Bug Fix |

---

## Slice Validity Tests (MANDATORY)

Before presenting any breakdown, apply all four tests to each proposed slice:

| Test         | Question                                              | Bad signal |
|--------------|-------------------------------------------------------|------------|
| Vertical     | Does it touch all layers needed to work end-to-end?   | "This is just the DB schema" |
| Demonstrable | Can I show it running without any other slice built?  | "This needs Slice 03 to be testable" |
| Atomic       | Is there exactly one clear deliverable?               | "This builds the whole user module" |
| Ordered      | Can I justify why it comes before the next slice?     | Two slices with no dependency between them |

> All paths end with a WAIT — no spec file or code may be created without explicit programmer approval.

---

## Path A — Fresh Project, New Feature
*(Codebase: None | Spec: None | Intent: New Feature)*

1. **Behavior Inventory** → follow Shared Definition above
2. **ADR Candidates** — identify every cross-cutting technology decision needed before slices can be written. For each: decision category, recommended choice + rationale, alternatives rejected. These become ADRs in Slice 00.
3. **Proposed Breakdown** — use Phase 1 format from microspec-v2.md. Add to each slice:
   - `Depends on:` — which prior slice this requires
   - `Testable when:` — observable condition confirming this slice is complete

---

## Path B — Existing Project, New Feature
*(Codebase: Exists | Spec: Exists | Intent: New Feature)*

**First:** Read `00-environment.md` (internalize ADRs) and `roadmap.md` (existing slices + status).

1. **ADR Compliance Check** — review new feature against all existing ADRs. Flag any tension:
   > "This feature might benefit from X, but ADR-001 mandates Y."
   Do NOT resolve — surface only. If no conflicts: state "No ADR conflicts detected."
2. **Behavior Inventory** → follow Shared Definition above. Flag any overlap with existing slices.
3. **Proposed Breakdown** — use Phase 1 format from microspec-v2.md. Add to each slice:
   - `Depends on:` / `Touches contracts of:` / `Testable when:`

---

## Path C — Retro-Spec, New Feature
*(Codebase: Exists | Spec: None | Intent: New Feature)*

1. **Codebase Audit** — document: language/runtime/frameworks, folder structure, persistence, inter-module communication, auth, how to run and test locally
2. **Implicit ADR Discovery** — extract every technology decision already baked in. For each: what it is, what it constrains, keep or revisit? Flag conflicts with new feature requirements — do NOT resolve.
3. **Slice 00 Proposal** — formalize existing environment + implicit ADRs.
   WAIT for approval: *"Do you approve this Slice 00 scope, or are there decisions to revisit first?"*
4. **Behavior Inventory** → follow Shared Definition above
5. **Proposed Breakdown** — use Phase 1 format from microspec-v2.md. Add `Depends on:` + `Testable when:` to each slice.

---

## Path D — Retro-Spec, Bug Fix
*(Codebase: Exists | Spec: None | Intent: Bug Fix)*

No code may be touched before a spec is approved (per microspec-v2.md).

1. **Bug Scoping** → follow Shared Definition above
2. **Codebase Audit (affected area only)** — what it does, implicit technology decisions, isolated or cross-cutting?
3. **Implicit ADR Discovery** — extract ADRs from affected area that constrain the fix approach:
   > "The affected area uses X, which means the fix must work within Y."
4. **Retro-Spec Proposal** — propose Slice 00 (environment + ADRs) + Slice 01 (broken feature + fix as subtasks). Add to the slice:
   - `Fix scope:` — what the fix corrects
   - `Testable when:` — bug no longer reproduces AND expected behavior is verified

   WAIT: *"A spec is required before the fix can proceed. Do you approve this retro-spec scope?"*

---

## Path E — Existing Project, Bug Fix
*(Codebase: Exists | Spec: Exists | Intent: Bug Fix)*

1. **Bug Scoping** → follow Shared Definition above
2. **Spec Fit Check** — read all specs + roadmap.md. Identify which spec owns the broken feature. Classify into exactly one:

   **Category 1 — AC Gap**: No existing AC covers this behavior. Spec is incomplete.
   > "AC-X does not cover this case. Fix requires adding AC-N to Slice NN."
   → Update spec before writing the fix.

   **Category 2 — AC Violation**: An AC covers this case but the implementation fails it.
   → Fix the implementation directly. No spec change needed.

   WAIT for programmer to confirm category before proceeding.

---

*Last updated: 2026-04-06*
