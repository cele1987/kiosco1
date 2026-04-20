from datetime import datetime

from database.connection import get_connection
from models.cart import CartItem


class SalesService:
    def finalize_sale(self, cart_items: list[CartItem], payments: list[dict]) -> int:
        subtotal = sum(item.original_total for item in cart_items)
        discount_total = sum(item.discount_amount for item in cart_items)
        total = sum(item.line_total for item in cart_items)
        total_cost = sum(item.line_cost for item in cart_items)
        gross_profit = total - total_cost

        # Guarda fecha/hora local del sistema (PC) en formato SQLite-friendly.
        sold_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
        with get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO sales(sold_at, subtotal, discount_total, total, total_cost, gross_profit)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (sold_at, subtotal, discount_total, total, total_cost, gross_profit),
            )
            sale_id = cur.lastrowid

            for item in cart_items:
                if item.quantity > item.stock_available:
                    raise ValueError(f"Stock insuficiente para {item.product_name}")

                item_cur = conn.execute(
                    """
                    INSERT INTO sale_items(
                        sale_id, product_id, product_name, quantity, unit_price, cost_price,
                        original_line_total, promo_line_total, discount_amount, promo_note
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sale_id,
                        item.product_id,
                        item.product_name,
                        item.quantity,
                        item.unit_price,
                        item.cost_price,
                        item.original_total,
                        item.promo_total,
                        item.discount_amount,
                        item.promo_note,
                    ),
                )

                if item.promo_total is not None:
                    conn.execute(
                        """
                        INSERT INTO promotions(
                            sale_item_id, promo_type, min_quantity, configured_price, created_at
                        ) VALUES (?, 'manual', NULL, ?, ?)
                        """,
                        (item_cur.lastrowid, item.promo_total, sold_at),
                    )

                conn.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (item.quantity, item.product_id),
                )

            for payment in payments:
                conn.execute(
                    "INSERT INTO sale_payments(sale_id, method, amount) VALUES (?, ?, ?)",
                    (sale_id, payment["method"], payment["amount"]),
                )

        return sale_id

    def list_sales(self, date_filter: str | None = None):
        query = "SELECT * FROM sales"
        params: tuple = ()
        if date_filter:
            query += " WHERE date(sold_at)=date(?)"
            params = (date_filter,)
        query += " ORDER BY sold_at DESC LIMIT 100"
        with get_connection() as conn:
            return conn.execute(query, params).fetchall()

    def get_sale_items(self, sale_id: int):
        with get_connection() as conn:
            return conn.execute(
                "SELECT * FROM sale_items WHERE sale_id = ? ORDER BY id", (sale_id,)
            ).fetchall()

    def get_daily_summary(self, date_filter: str):
        with get_connection() as conn:
            totals = conn.execute(
                """
                SELECT
                    COALESCE(SUM(total),0) AS total_sold,
                    COUNT(*) AS sales_count,
                    COALESCE(SUM(discount_total),0) AS discounts,
                    COALESCE(SUM(total_cost),0) AS total_cost,
                    COALESCE(SUM(gross_profit),0) AS gross_profit
                FROM sales
                WHERE date(sold_at)=date(?)
                """,
                (date_filter,),
            ).fetchone()
            by_method = conn.execute(
                """
                SELECT method, COALESCE(SUM(amount),0) AS amount
                FROM sale_payments sp
                JOIN sales s ON s.id = sp.sale_id
                WHERE date(s.sold_at)=date(?)
                GROUP BY method
                ORDER BY method
                """,
                (date_filter,),
            ).fetchall()
        return totals, by_method
