## Overview
Build the complete data preparation pipeline: seed `data/raw/` with "dirty" synthetic invoices, PII scrub them into `data/cleaned/`, generate synthetic SFT pairs, generate DPO preference pairs, and version all datasets with DVC.

Depends on: Slice 00
Testable when: `dvc status` shows no changes, `data/sft/train.jsonl` has ≥2000 lines, `data/dpo/pairs.jsonl` has ≥500 pairs, `git log --oneline -1` shows "dataset v1" commit.

---

## CONTRACT

### Data Shapes

**SFT record** (`data/sft/train.jsonl`, `data/sft/val.jsonl`) — one JSON object per line:
```json
{
  "messages": [
    {"role": "user", "content": "Extract structured JSON from this invoice:\n<invoice_text>"},
    {"role": "assistant", "content": "{\"vendor\": \"...\", \"invoice_id\": \"...\", \"date\": \"...\", \"total\": 0.00, \"currency\": \"INR\", \"line_items\": [...]}"}
  ]
}
```

**DPO record** (`data/dpo/pairs.jsonl`) — one JSON object per line:
```json
{
  "prompt": "Extract structured JSON from this invoice:\n<invoice_text>",
  "chosen": "{...valid full JSON...}",
  "rejected": "{...missing fields or hallucinated total...}"
}
```

**Cleaned invoice** (`data/cleaned/`) — plain text `.txt` files, PII entities replaced with `[REDACTED_<TYPE>]` placeholders.

---

## INTERNAL

### Technical Specification
- `piiscrub==0.3.0` for PII scrubbing (entities: PERSON, EMAIL, IBAN, PHONE, ORG)
- `generate_data.py` uses Python `random` + template strings — no external API needed
- Train/val split: 90/10 from total generated pairs
- DPO rejection mutations: (1) drop random required field, (2) corrupt total by ±random amount, (3) truncate line_items to empty list

### Acceptance Criteria
- AC-1: `data/cleaned/` contains same file count as `data/raw/` (after seeding) with no raw PII strings (PERSON/EMAIL/PHONE/IBAN/ORG).
- AC-2: `data/sft/train.jsonl` has ≥1800 lines; `data/sft/val.jsonl` has ≥200 lines.
- AC-3: Every SFT record parses with `json.loads()` and contains the `messages` key with exactly 2 entries (user + assistant).
- AC-4: `data/dpo/pairs.jsonl` has ≥500 lines; each record has `prompt`, `chosen`, `rejected` keys.
- AC-5: `dvc status` outputs nothing (all data files tracked and committed).
- AC-6: `git log --oneline -1` message contains "dataset v1".

### Subtasks
1. **`src/generate_data.py` (Seeding Mode)**: Implement `--seed-raw <count>` flag (default 50) to generate text invoices containing PII (names, emails, etc.) into `data/raw/` for scrubbing verification.
2. **`src/scrub.py`**: Shell-invocable script wrapping piiscrub CLI; reads `data/raw/`, writes to `data/cleaned/`; logs entity counts per file to stdout.
3. **`src/generate_data.py` (SFT Mode)**: Build template pool (≥10 vendor names, ≥5 currencies, ≥3 line-item categories, OCR noise patterns); generate N SFT pairs into `data/sft/`. Accept `--count` CLI arg (default 3000).
4. **`src/generate_dpo.py`**: Load `data/sft/train.jsonl`, mutate correct outputs into 3 rejection types; write pairs to `data/dpo/pairs.jsonl`. Accept `--count` CLI arg (default 1000).
5. **DVC versioning**: `dvc add data/raw/ data/cleaned/ data/sft/ data/dpo/` → `git add` → `git commit -am "dataset v1 — <N> invoice pairs"`.

### Out of Scope
- Real invoice OCR (raw files are assumed to be plain text for now)
- LLM-assisted synthetic generation (templates only in this slice)
- Multilingual invoice support

---

## Change Log
- 2026-04-08: Updated AC-1 and Subtask 1/3 to include `--seed-raw` mode to make AC-1 verifiable in a synthetic workflow.
