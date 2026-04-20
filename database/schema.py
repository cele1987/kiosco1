from database.connection import get_connection


def initialize_database() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                cost_price REAL NOT NULL CHECK(cost_price >= 0),
                sale_price REAL NOT NULL CHECK(sale_price >= 0),
                stock INTEGER NOT NULL DEFAULT 0,
                code TEXT
            );

            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sold_at TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount_total REAL NOT NULL,
                total REAL NOT NULL,
                total_cost REAL NOT NULL,
                gross_profit REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                cost_price REAL NOT NULL,
                original_line_total REAL NOT NULL,
                promo_line_total REAL,
                discount_amount REAL NOT NULL DEFAULT 0,
                promo_note TEXT,
                FOREIGN KEY(sale_id) REFERENCES sales(id) ON DELETE CASCADE,
                FOREIGN KEY(product_id) REFERENCES products(id)
            );

            CREATE TABLE IF NOT EXISTS sale_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                method TEXT NOT NULL,
                amount REAL NOT NULL,
                FOREIGN KEY(sale_id) REFERENCES sales(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS promotions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_item_id INTEGER,
                promo_type TEXT NOT NULL,
                min_quantity INTEGER,
                configured_price REAL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(sale_item_id) REFERENCES sale_items(id) ON DELETE CASCADE
            );
            """
        )
