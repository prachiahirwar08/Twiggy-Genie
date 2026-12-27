
import json
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"

def load_restaurants():
    file_path = DATA_DIR / "restaurants.json"

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data

def load_dishes():
    file_path = DATA_DIR / "dishes.json"

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data

def load_intents():
    file_path = DATA_DIR / "intents.json"

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data

if __name__ == "__main__":
    restaurants = load_restaurants()
    dishes = load_dishes()
    intents = load_intents()

    print("Restaurants Loaded:", len(restaurants))
    print("Dishes Loaded:", len(dishes))
    print("Sample Intents:", len(intents))
