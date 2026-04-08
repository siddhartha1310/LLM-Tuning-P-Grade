# evals.md — Eval Generation & Lifecycle Playbook
Single source of truth for how evals are written, maintained, and run across environments.
Location: project root alongside GEMINI.md, MEMORY.md, skills.md.

---
---

## Eval Generation Rules
Concept: Every feature with acceptance criteria MUST have a corresponding test.
These rules ensure tests are environment-agnostic, traceable, and validate real system behavior.

---

### The 10 Mandatory Testing Rules (HARD RULES)

**RULE 1: Every Acceptance Criterion (AC) MUST be testable**
- Avoid vague language like "works", "properly", "correctly".
- Each AC must be verifiable via code, system state, or observable behavior.
- If an AC is not testable → it must be rewritten.

**RULE 2: Every AC MUST have at least one test**
- No AC should exist without a corresponding test.
- Tests must validate real behavior, not assumptions.

**RULE 3: Choose the correct test type based on AC nature**
- **FUNCTION** (pure logic, no external dependency) → must have an eval/unit test.
- **INTEGRATION** (DB, API, filesystem, Docker, external services) → must have an integration test using real components.
- **E2E** (UI, CLI, full user flow, system interaction) → must have an end-to-end test simulating real usage.
> If Rule 3 would require INTEGRATION or E2E tests and they are missing → REJECT the spec.
> Self-check: "Can all tests pass while the system is still broken?" If yes → tests are insufficient.

---

### Detailed Logging Requirement (MANDATORY)
Use `loguru` for all eval logging. Each test MUST log:
- Start and AC identifier: `logger.info("Starting test for AC-X: <criteria_name>")`
- Input data used and actual vs. expected result before assertion
- Final verdict: `logger.success("AC-X PASSED")` on success

Every AC must have a corresponding log entry. Result file is invalid if any AC log is missing.

---

## Integrity & Truthfulness in Evaluation (MANDATORY)

### Pre-Execution Environment Declaration (MANDATORY)
Before executing or writing any result file, the AI MUST state one of the following in chat — BEFORE any eval script is run or any result file is created:

> "I CAN execute this eval in this session. I will run it now via tool and paste the raw output."

OR

> "I CANNOT execute this eval in this session. Reason: [missing runtime / no Docker / no DB / no network]. All ACs will be marked PENDING USER EXECUTION. No PASS verdicts will be written."

- STRICTLY PROHIBITED: Writing a result file without first making this declaration in chat.
- STRICTLY PROHIBITED: Writing any PASS verdict after declaring CANNOT execute.
- STRICTLY PROHIBITED: Inferring a PASS from reading the implementation — this is a Synthetic Pass.

---

### Eval Results & Transparency
- Every evaluation run MUST generate a detailed result file.
- File location: `docs/<domain>/evals/results/NN-<feature>.result.md`
- **Deep Verification Rule (Hard Rule)**: The result file must not just say "Pass". It MUST include:
  - **Input Data**: The exact raw data passed into the function (referenced from fixtures).
  - **Raw Output**: The exact data received back from the system.
  - **Log Evidence**: Actual code-fenced log output for **every AC tested**.
  - **Verification Logic**: A clear explanation of *why* this constitutes a pass.

### Execution Attestation Block (MANDATORY — every result file is INVALID without this)
Every `.result.md` file MUST begin with this block BEFORE any AC verdict is written:

```
## Execution Attestation
- Execution Method: [ AI ran via tool call ] | [ PENDING USER EXECUTION ]

### If AI ran — paste exact command and raw stdout/stderr (no paraphrasing, no truncation):
Command:
\```
<exact command, e.g.: pytest docs/domain/evals/01-feature.eval.py -v>
\```

Raw terminal output:
\```
<unedited stdout/stderr — if this section is empty, the result file is INVALID>
\```

### If PENDING USER EXECUTION:
- ALL AC verdicts in this file are marked: PENDING USER EXECUTION
- No AC may be marked PASS until the programmer runs the above command and confirms output
```

Rules:
- A result file with an empty "Raw terminal output" block is considered FABRICATED and INVALID.
- The AI may NEVER paraphrase, summarize, or reconstruct terminal output — only paste verbatim.
- If output is too long, paste the first and last 50 lines with a note: "[truncated — full log at path/to/file.log]"

### Reproduction Script (MANDATORY)
Every result file MUST include a copy-paste runnable command to reproduce the eval.
If the AI cannot provide a working command → eval is PENDING USER EXECUTION.

---

## Anti-Workaround Rules (HARD RULES)
The following patterns are STRICTLY PROHIBITED in all eval scripts. Any eval found containing these patterns is considered INVALID and must be rewritten:

1. **No Subject Mocking**
   PROHIBITED to mock the function, class, or module being tested inside its own eval. Mocking a thing to test itself is circular and proves nothing about real behavior.

2. **No Trivial Assertions**
   PROHIBITED: `assert True`, `assert result is not None` without further field-level checks, or any assertion that cannot logically fail given valid inputs. Every assertion must be capable of failing if the implementation is wrong.

3. **No Silent Exception Swallowing**
   PROHIBITED to wrap test logic in bare `try/except` and claim PASS when the exception was caught and discarded. All unexpected exceptions must surface as test FAIL.

4. **No Skip Flags Without Declaration**
   PROHIBITED to use `@pytest.mark.skip`, `unittest.skip`, `xit`, or any equivalent without flagging it to the programmer in chat immediately. Every skipped test MUST be tracked in roadmap.md under `## Eval Debt`.

5. **No Circular Expected Values**
   PROHIBITED to compute the expected value by calling the same implementation under test, then asserting output equals itself. Expected values must come from fixtures or be authored independently before the implementation is written.

6. **No Fixture Fabrication**
   PROHIBITED to write fixture content that is derived from reading the implementation output. Fixtures must be authored from the spec's AC requirements, not from observed behavior.

7. **No Implicit Pass by Absence**
   PROHIBITED to claim an AC passes because "no error was raised" unless the AC explicitly states that absence of error is the success condition. All pass conditions must be positively asserted.

---

### Eval File Rules
- **Structure**: All evaluation scripts are stored in a flat `evals/` directory. Fixtures and results are stored in their respective flat subdirectories:
  - Scripts: `docs/<domain>/evals/NN-feature.eval.py`
  - Fixtures: `docs/<domain>/evals/fixtures/NN-feature.fixture.py`
  - Results: `docs/<domain>/evals/results/NN-feature.result.md`
- Every eval file must begin with this header block:

```
// Feature: <feature name>
// Spec: docs/<domain>/spec/NN-<feature>.md
// Test Types Included: FUNCTION | INTEGRATION | E2E
// Last reviewed: [YYYY-MM-DD]
// Status: stable | wip | deprecated
```

- Each script MUST contain ALL relevant tests (Functional, Integration, and E2E) required to verify its linked spec.
- Test files must only test ACs from its linked spec — no cross-spec logic in one file.
- When linked spec is archived to history/, review evals and update or mark deprecated.

---

### Environment-Agnostic Evals
STRICTLY PROHIBITED: Hardcoding environment URLs, credentials, simulator endpoints, or API keys.
Read all environment config from process.env or a centralized config loader.

---

### Seed Data & Fixtures
- **No Hardcoded Test Data (Hard Rule)**: It is STRICTLY PROHIBITED to have hardcoded test strings, query objects, or expected results inside test scripts. 
- **Mandatory Usage**: All test data MUST be stored in `docs/<domain>/evals/fixtures/` and imported.
- All fixture data must come from spec AC requirements — never from observed implementation output.
- Fixtures must be realistic but never contain real PII or production credentials.

---

### Eval–Spec Traceability
- Add a comment above each eval block referencing its source AC:
  `// AC: <criteria description> [spec: docs/<domain>/spec/NN-<feature>.md#AC-N]`
- If an AC has no eval, it is considered untested and MUST be flagged to the user.

---

### Eval Lifecycle Tagging
- Every eval block MUST carry a status tag:

```
// @status: stable      ← trusted, runs in CI, fails build if broken
// @status: wip         ← feature incomplete, runs but does NOT fail build
// @status: deprecated  ← spec changed, skipped with warning logged in CI
```

- Deprecated and wip evals must be tracked in `docs/<domain>/spec/roadmap.md` — `## Eval Debt` section.

#### Eval Debt Format
```markdown
## Eval Debt
- [ ] <feature>.eval.ts — deprecated, reason: <spec change summary>
- [ ] <feature>.eval.ts — wip, complete after: <pending feature>
```

- **Zero Debt Rule:** Eval Debt must be zero before any UAT deployment or merging to main.
- STRICTLY PROHIBITED: Merging to main or deploying to UAT with any eval tagged wip or deprecated.

---
---

*Last updated: 2026-04-06*
