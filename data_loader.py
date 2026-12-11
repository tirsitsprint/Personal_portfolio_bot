
import json
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Portfolio JSON file
DATA_FILE = BASE_DIR / "data" / "portfolio.json"


def load_portfolio():
    """Load portfolio information from JSON."""

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_portfolio(portfolio):
    """Save portfolio information without losing existing data."""

    temporary_file = DATA_FILE.with_suffix(".tmp")

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            portfolio,
            file,
            indent=4,
            ensure_ascii=False
        )

    temporary_file.replace(DATA_FILE)
