import csv
import random
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "bulk_data"
OUTPUT_DIR.mkdir(exist_ok=True)


def generate_csv(record_count, start_phone, filename):

    file_path = OUTPUT_DIR / filename

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow(["name", "salary", "phone"])

        for i in range(record_count):

            writer.writerow([
                f"Test Employee {i + 1}",
                random.randint(25000, 150000),
                str(start_phone + i)
            ])

    print(f"Generated {record_count} records: {file_path}")


generate_csv(10000, 8000000000, "employees_10k_sync.csv")
generate_csv(10000, 8100000000, "employees_10k_async.csv")

generate_csv(50000, 8200000000, "employees_50k_sync.csv")
generate_csv(50000, 8300000000, "employees_50k_async.csv")

generate_csv(100000, 8400000000, "employees_100k_sync.csv")
generate_csv(100000, 8500000000, "employees_100k_async.csv")