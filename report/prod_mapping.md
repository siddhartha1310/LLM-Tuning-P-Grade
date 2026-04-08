# Production Mapping Report

## Field Definitions
- `vendor`: Legal name of the service provider
- `invoice_id`: Alphanumeric reference number
- `date`: YYYY-MM-DD format
- `total`: Float value (inclusive of taxes)
- `currency`: 3-letter ISO code (e.g., INR, USD, EUR)
- `line_items`: Array of objects {description, quantity, amount}

## Target Systems
- **ERP**: Mapping to `Vendors` and `Payables` tables
- **Accounting**: Direct export to `Odoo` / `SAP` JSON import schemas
