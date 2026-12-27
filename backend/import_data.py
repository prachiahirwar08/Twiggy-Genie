import json
from backend.database import SessionLocal
from backend.models import Restaurant, Dish

def import_data():
    db = SessionLocal()

    try:
        with open("data/restaurants.json", encoding="utf-8") as f:
            restaurants = json.load(f)

        with open("data/dishes.json", encoding="utf-8") as f:
            dishes = json.load(f)

        db.query(Dish).delete()
        db.query(Restaurant).delete()

        restaurant_map = {}

        for r in restaurants:
            restaurant = Restaurant(
                name=r["name"],
                city=r["city"],
                cuisine=r["cuisine"],
                rating=r["rating"],
                is_open=r["is_open"],
                description=r["description"]
            )

            db.add(restaurant)
            db.flush()

            restaurant_map[r["id"]] = restaurant.id

        for d in dishes:
            dish = Dish(
                restaurant_id=restaurant_map[d["restaurant_id"]],
                name=d["name"],
                price=d["price"],
                diet=d["veg_type"],
                spice_level=d["spice_level"],
                allergens=json.dumps(d["allergens"]),
                prep_time=d["prep_minutes"],
                jain_friendly=d["jain_friendly"]
            )

            db.add(dish)

        db.commit()

        print("Restaurants imported:", len(restaurants))
        print("Dishes imported:", len(dishes))

    except Exception as e:
        db.rollback()
        print("Import failed:", e)

    finally:
        db.close()

if __name__ == "__main__":
    import_data()