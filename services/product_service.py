from database.connection import get_connection
from models.product import Product


class ProductService:
    def list_products(self, search: str = "") -> list[Product]:
        query = "SELECT * FROM products"
        params: tuple = ()
        if search:
            query += " WHERE name LIKE ? OR category LIKE ? OR code LIKE ?"
            wildcard = f"%{search}%"
            params = (wildcard, wildcard, wildcard)
        query += " ORDER BY name"
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [Product(**dict(r)) for r in rows]

    def get_product(self, product_id: int) -> Product | None:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return Product(**dict(row)) if row else None

    def create_product(self, product: Product) -> int:
        with get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO products(name, category, cost_price, sale_price, stock, code)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (product.name, product.category, product.cost_price, product.sale_price, product.stock, product.code),
            )
            return cur.lastrowid

    def update_product(self, product: Product) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE products
                SET name=?, category=?, cost_price=?, sale_price=?, stock=?, code=?
                WHERE id=?
                """,
                (
                    product.name,
                    product.category,
                    product.cost_price,
                    product.sale_price,
                    product.stock,
                    product.code,
                    product.id,
                ),
            )

    def delete_product(self, product_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
