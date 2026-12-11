import csv
import json
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "drivers.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "drivers.json"
FIELDS = ["driverId", "name", "certified", "wage-plan"]


def main():
    """Convierte data/drivers.csv en una lista de registros JSON.

    Solo se conservan los campos driverId, name, certified y wage-plan; el
    número de seguridad social (ssn) y la dirección (location) se omiten.
    Los valores se dejan como texto, tal como vienen en el CSV.
    """
    with open(INPUT_FILE, encoding="utf-8", newline="") as file:
        records = [{field: row[field] for field in FIELDS} for row in csv.DictReader(file)]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()
