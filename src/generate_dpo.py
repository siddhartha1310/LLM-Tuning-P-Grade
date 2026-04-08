import argparse
import json
import random
from pathlib import Path

def mutate_rejected(chosen_json: dict):
    mutation_type = random.choice(["field_drop", "total_corrupt", "empty_list"])
    rejected = chosen_json.copy()
    
    if mutation_type == "field_drop":
        key_to_drop = random.choice(["total", "date", "invoice_id", "vendor"])
        if key_to_drop in rejected:
            del rejected[key_to_drop]
    
    elif mutation_type == "total_corrupt":
        if "total" in rejected:
            # Corrupt by +/- 10-50%
            factor = random.uniform(0.5, 1.5)
            if 0.9 <= factor <= 1.1: factor = 1.5 # Ensure significant change
            rejected["total"] = round(rejected["total"] * factor, 2)
            
    elif mutation_type == "empty_list":
        rejected["line_items"] = []
        
    return rejected

def main():
    parser = argparse.ArgumentParser(description="DPO Data Generator")
    parser.add_argument("--count", type=int, default=1000, help="Number of DPO pairs to generate")
    args = parser.parse_args()

    sft_train = Path("data/sft/train.jsonl")
    output_file = Path("data/dpo/pairs.jsonl")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    if not sft_train.exists():
        print(f"Error: {sft_train} not found.")
        return

    with open(sft_train, "r") as f:
        sft_records = [json.loads(line) for line in f]
    
    if len(sft_records) < args.count:
        print(f"Warning: Only {len(sft_records)} SFT records available. Generating {len(sft_records)} DPO pairs.")
        args.count = len(sft_records)

    print(f"Generating {args.count} DPO pairs in {output_file}...")
    
    dpo_records = []
    selected_sft = random.sample(sft_records, args.count)
    
    for sft in selected_sft:
        prompt = sft["messages"][0]["content"]
        chosen = sft["messages"][1]["content"]
        
        chosen_json = json.loads(chosen)
        rejected_json = mutate_rejected(chosen_json)
        
        dpo_record = {
            "prompt": prompt,
            "chosen": chosen,
            "rejected": json.dumps(rejected_json)
        }
        dpo_records.append(dpo_record)
        
    with open(output_file, "w") as f:
        for r in dpo_records:
            f.write(json.dumps(r) + "\n")
            
    print("Done.")

if __name__ == "__main__":
    main()
