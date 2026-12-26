import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


dishes = load_json("dishes.json")

restaurants = load_json("restaurants.json")

intents = load_json("intents.json")