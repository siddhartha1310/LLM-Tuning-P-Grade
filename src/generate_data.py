import argparse
import os
import random
import uuid
import json
from pathlib import Path

# Template pools
VENDORS = [
    "Global Tech Solutions", "Apex Manufacturing", "Riverside Consulting",
    "Starlight Logistics", "Pinnacle Supplies", "Eco-Friendly Pack",
    "Blue Horizon Media", "Swift Courier Services", "Quantum Soft", "Nexus Engineering"
]

CURRENCIES = ["USD", "EUR", "GBP", "INR", "JPY"]

LINE_ITEM_TYPES = [
    "Consulting Fees", "Software License", "Hardware Parts", "Shipping Fee",
    "Marketing Campaign", "Office Rent", "Subscription Service", "Maintenance",
    "Training Workshop", "Graphic Design"
]

FIRST_NAMES = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
DOMAINS = ["example.com", "testmail.org", "invoice.net", "corp.local"]

def generate_pii():
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    name = f"{first} {last}"
    email = f"{first.lower()}.{last.lower()}@{random.choice(DOMAINS)}"
    phone = f"+{random.randint(1, 99)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
    # Simple IBAN-like string
    iban = f"IN{random.randint(10, 99)}APEX{random.randint(10**10, 10**11-1)}"
    return {"name": name, "email": email, "phone": phone, "iban": iban}

def generate_invoice_data():
    vendor = random.choice(VENDORS)
    invoice_id = f"INV-{random.randint(10000, 99999)}"
    date = f"202{random.randint(0, 5)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
    currency = random.choice(CURRENCIES)
    
    line_items = []
    total = 0
    for _ in range(random.randint(1, 5)):
        desc = random.choice(LINE_ITEM_TYPES)
        qty = random.randint(1, 10)
        price = round(random.uniform(50, 2000), 2)
        subtotal = round(qty * price, 2)
        total += subtotal
        line_items.append({
            "description": desc,
            "quantity": qty,
            "unit_price": price,
            "subtotal": subtotal
        })
    
    total = round(total, 2)
    
    # Redacted version for SFT (simulating post-scrub)
    text = f"""INVOICE: {invoice_id}
Date: {date}
Vendor: {vendor}
Contact Person: [REDACTED_PERSON]
Email: [REDACTED_EMAIL]
Phone: [REDACTED_PHONE]
Payment Info (IBAN): [REDACTED_IBAN]

-----------------------------------------
Items:
"""
    for item in line_items:
        text += f"- {item['description']}: {item['quantity']} x {item['unit_price']} = {item['subtotal']}\n"
    
    text += f"-----------------------------------------\n"
    text += f"TOTAL: {currency} {total}\n"
    
    json_output = {
        "vendor": vendor,
        "invoice_id": invoice_id,
        "date": date,
        "total": total,
        "currency": currency,
        "line_items": line_items
    }
    
    return text, json_output

def generate_raw_invoice(output_dir: Path):
    pii = generate_pii()
    vendor = random.choice(VENDORS)
    invoice_id = f"INV-{random.randint(10000, 99999)}"
    date = f"202{random.randint(0, 5)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
    
    content = f"""INVOICE: {invoice_id}
Date: {date}
Vendor: {vendor}
Contact Person: {pii['name']}
Email: {pii['email']}
Phone: {pii['phone']}
Payment Info (IBAN): {pii['iban']}

-----------------------------------------
Items:
"""
    total = 0
    for _ in range(random.randint(1, 5)):
        item = random.choice(LINE_ITEM_TYPES)
        qty = random.randint(1, 10)
        price = round(random.uniform(50, 2000), 2)
        subtotal = round(qty * price, 2)
        total += subtotal
        content += f"- {item}: {qty} x {price} = {subtotal}\n"
    
    content += f"-----------------------------------------\n"
    content += f"TOTAL: {random.choice(CURRENCIES)} {round(total, 2)}\n"
    
    file_path = output_dir / f"{invoice_id}_{uuid.uuid4().hex[:8]}.txt"
    with open(file_path, "w") as f:
        f.write(content)

def main():
    parser = argparse.ArgumentParser(description="Synthetic Data Generator")
    parser.add_argument("--seed-raw", type=int, help="Number of raw text invoices to generate in data/raw/")
    parser.add_argument("--count", type=int, help="Number of SFT pairs to generate in data/sft/")
    args = parser.parse_args()

    if args.seed_raw:
        output_dir = Path("data/raw")
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Generating {args.seed_raw} raw invoices in {output_dir}...")
        for _ in range(args.seed_raw):
            generate_raw_invoice(output_dir)
        print("Done.")

    if args.count:
        output_dir = Path("data/sft")
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Generating {args.count} SFT pairs in {output_dir}...")
        
        pairs = []
        for _ in range(args.count):
            text, json_data = generate_invoice_data()
            record = {
                "messages": [
                    {"role": "user", "content": f"Extract structured JSON from this invoice:\n{text}"},
                    {"role": "assistant", "content": json.dumps(json_data)}
                ]
            }
            pairs.append(record)
        
        random.shuffle(pairs)
        split_idx = int(0.9 * len(pairs))
        train_pairs = pairs[:split_idx]
        val_pairs = pairs[split_idx:]
        
        with open(output_dir / "train.jsonl", "w") as f:
            for p in train_pairs:
                f.write(json.dumps(p) + "\n")
        
        with open(output_dir / "val.jsonl", "w") as f:
            for p in val_pairs:
                f.write(json.dumps(p) + "\n")
                
        print(f"Done. Train: {len(train_pairs)}, Val: {len(val_pairs)}")

if __name__ == "__main__":
    main()
