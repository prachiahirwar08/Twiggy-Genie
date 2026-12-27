from sqlalchemy import inspect, text
from backend.database import engine

inspector = inspect(engine)

if "orders" not in inspector.get_table_names():
    print("Orders table does not exist. Run init_db first.")
else:
    columns = [column["name"] for column in inspector.get_columns("orders")]

    with engine.begin() as connection:

        if "created_at" not in columns:
            connection.execute(
                text("ALTER TABLE orders ADD COLUMN created_at VARCHAR DEFAULT ''")
            )
            print("created_at column added")

        if "delivery_address" not in columns:
            connection.execute(
                text("ALTER TABLE orders ADD COLUMN delivery_address VARCHAR DEFAULT ''")
            )
            print("delivery_address column added")

    print("Database migration completed successfully!")