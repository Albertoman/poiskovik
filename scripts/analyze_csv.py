import csv
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.csv_utils import parse_rubrics


def main(csv_path: str) -> None:
    rows = []

    with open(csv_path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames

        for index, row in enumerate(reader, start=1):
            row["generated_id"] = index
            rows.append(row)

    dates = [
        datetime.strptime(row["created_date"], "%Y-%m-%d %H:%M:%S")
        for row in rows
    ]

    text_lengths = [len(row["text"]) for row in rows]

    rubrics_counter = Counter()
    for row in rows:
        rubrics_counter.update(parse_rubrics(row["rubrics"]))

    print("Columns:", columns)
    print("Rows:", len(rows))
    print("Has id column:", "id" in columns)
    print("Date min:", min(dates))
    print("Date max:", max(dates))
    print("Text length min:", min(text_lengths))
    print("Text length avg:", round(sum(text_lengths) / len(text_lengths), 2))
    print("Text length max:", max(text_lengths))
    print("Top rubrics:")
    for rubric, count in rubrics_counter.most_common(10):
        print(f"  {rubric}: {count}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/analyze_csv.py data/posts.csv")
        raise SystemExit(1)

    main(sys.argv[1])
