"""Executes all 8 notebooks sequentially in-place to populate execution outputs."""

import os
import subprocess
import glob

notebooks = sorted(glob.glob("notebooks/*.ipynb"))
print(f"Found {len(notebooks)} notebooks to execute: {notebooks}")

for nb in notebooks:
    print(f"\n>>> Executing {nb} in-place...")
    cmd = [
        "python3", "-m", "jupyter", "nbconvert",
        "--to", "notebook",
        "--execute",
        "--inplace",
        "--ExecutePreprocessor.timeout=300",
        nb
    ]
    res = subprocess.run(cmd)
    if res.returncode == 0:
        print(f"✅ Successfully executed {nb}")
    else:
        print(f"⚠️ Error executing {nb} (return code: {res.returncode})")

print("\nAll notebooks processed.")
