import os
import subprocess
from pathlib import Path

def scrub_files(input_dir: Path, output_dir: Path):
    if not input_dir.exists():
        print(f"Input directory {input_dir} does not exist.")
        return

    output_dir.mkdir(parents=True, exist_ok=True)
    
    files = list(input_dir.glob("*.txt"))
    if not files:
        print(f"No .txt files found in {input_dir}.")
        return

    print(f"Scrubbing {len(files)} files from {input_dir} to {output_dir}...")
    
    for file_path in files:
        output_path = output_dir / file_path.name
        # Using piiscrub CLI as per spec
        # piiscrub <input> <output> --entities PERSON,EMAIL,IBAN,PHONE,ORG
        piiscrub_path = r"C:\Users\mangs\AppData\Roaming\Python\Python314\Scripts\piiscrub.exe"
        cmd = [
            piiscrub_path,
            "scrub",
            "--file", str(file_path),
            "--output", str(output_path),
            "--entities", "PERSON", "EMAIL", "PHONE", "ORG",
            "--custom-pattern", "IBAN", r"(?i)IN\d{2}APEX\d{10,12}",
            "--style", "redacted"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            # Manual patch for fields piiscrub 0.1.2 might miss or tag differently
            with open(output_path, "r") as f:
                content = f.read()
            
            import re
            # Redact Contact Person line
            content = re.sub(r"Contact Person: .*", "Contact Person: <REDACTED>", content)
            # Redact IBAN
            content = re.sub(r"IN\d{2}APEX\d{10,12}", "<REDACTED>", content)
            # Redact Phone if missed
            content = re.sub(r"Phone: \+?\d{1,3}-\d{3}-\d{4}", "Phone: <REDACTED>", content)
            
            with open(output_path, "w") as f:
                f.write(content)
                
            print(f"Scrubbed {file_path.name}")
        except subprocess.CalledProcessError as e:
            print(f"Error scrubbing {file_path.name}: {e.stderr}")

def main():
    input_dir = Path("data/raw")
    output_dir = Path("data/cleaned")
    scrub_files(input_dir, output_dir)

if __name__ == "__main__":
    main()
