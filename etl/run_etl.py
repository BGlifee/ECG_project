from etl.config import PATHS
from etl.extract_ecg import extract_all
from etl.load_db import load


def main():
    records = extract_all(PATHS.mitdb_dir)
    print(f"Extracted {len(records)} records from {PATHS.mitdb_dir}")
    load(records)
    print("✅ Loaded into Postgres (schema ecg).")


if __name__ == "__main__":
    main()
