# Model Card — Invoice Extractor

## Model Details
- **Base Model**: Qwen3-4B
- **Adapter Type**: LoRA / QLoRA
- **Format**: GGUF (Q4_K_M)
- **Primary Task**: Structured JSON extraction from invoices

## Training Data
- **Synthetic Dataset**: 2k–5k pairs generated via `src/generate_data.py`
- **PII Handling**: Scrubbed via `piiscrub`

## Intended Use
- Automated invoice data entry
- Structured data extraction for accounting workflows

## Out of Scope
- Hand-written invoices
- Non-invoice documents (receipts, bills of lading, etc.)
