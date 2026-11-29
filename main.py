import argparse
import csv
from datetime import datetime
from pathlib import Path

from priority import Complaint, prioritize_complaints


REQUIRED_COLUMNS = {
    "complaint_id", "publication_id", "reporter_id", "category", "submitted_at"
}


def load_complaints(path: Path) -> list[Complaint]:
    complaints = []

    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        missing = REQUIRED_COLUMNS.difference(reader.fieldnames or [])

        if missing:
            raise ValueError(f"Не хватает столбцов: {', '.join(sorted(missing))}")

        for row in reader:
            try:
                complaints.append(
                    Complaint(
                        complaint_id=int(row["complaint_id"]),
                        publication_id=int(row["publication_id"]),
                        reporter_id=int(row["reporter_id"]),
                        category=row["category"],
                        submitted_at=datetime.fromisoformat(row["submitted_at"]),
                    )
                )
            except (TypeError, ValueError) as error:
                raise ValueError(f"Строка {reader.line_num}: {error}") from error

    return complaints


def main() -> int:
    parser = argparse.ArgumentParser(description="Сформировать очередь модерации")
    parser.add_argument("csv_file", type=Path, help="CSV-файл с жалобами")
    args = parser.parse_args()

    try:
        cards = prioritize_complaints(load_complaints(args.csv_file))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"Ошибка: {error}\n")

    if not cards:
        print("Очередь пуста.")
        return 0

    for number, card in enumerate(cards, start=1):
        print(
            f"{number}. Публикация {card.publication_id} | "
            f"{card.priority} | жалоб: {card.complaint_count}"
        )
        print(f"   {card.explanation}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())