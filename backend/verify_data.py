from pathlib import Path
import json

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

print("=" * 45)
print("TWIGGY GENIE - DATASET VERIFICATION")
print("=" * 45)

files = list(DATA_DIR.rglob("*"))

if not files:
    print("Data folder is empty!")

for file in files:
    if file.is_file():
        print("\nFile:", file.name)

        if file.suffix.lower() == ".json":
            with open(file, encoding="utf-8-sig") as f:
                data = json.load(f)

            print("Data type:", type(data).__name__)

            if isinstance(data, list):
                print("Records:", len(data))
                if data:
                    print("First record:", data[0])

            elif isinstance(data, dict):
                print("Available keys:", list(data.keys()))

print("\nVerification completed!")