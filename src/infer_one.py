import sys
import os
import json
import ollama

# Set thread limits for stability
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

def infer(model_name, prompt):
    try:
        response = ollama.generate(model=model_name, prompt=prompt, stream=False)
        return response['response']
    except Exception as e:
        return f"ERROR: {str(e)}"

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python infer_one.py <model_name> <prompt>")
        sys.exit(1)
    
    model_name = sys.argv[1]
    prompt = sys.argv[2]
    print(infer(model_name, prompt))
