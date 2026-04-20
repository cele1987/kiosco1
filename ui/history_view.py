from datetime import date

import customtkinter as ctk

from services.sales_service import SalesService
from utils.formatters import money


class HistoryView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.service = SalesService()
        self.date_var = ctk.StringVar(value=str(date.today()))
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        row = ctk.CTkFrame(self)
        row.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(row, text="Fecha (YYYY-MM-DD)").pack(side="left", padx=4)
        ctk.CTkEntry(row, textvariable=self.date_var, width=130).pack(side="left", padx=4)
        ctk.CTkButton(row, text="Filtrar", command=self.refresh).pack(side="left", padx=4)

        self.sales_box = ctk.CTkTextbox(self)
        self.sales_box.pack(fill="both", expand=True, padx=10, pady=10)

    def refresh(self):
        self.sales_box.delete("1.0", "end")
        sales = self.service.list_sales(self.date_var.get().strip())
        if not sales:
            self.sales_box.insert("end", "Sin ventas para esta fecha.\n")
            return
        for s in sales:
            self.sales_box.insert(
                "end",
                f"Venta #{s['id']} | {s['sold_at']} | Subtotal {money(s['subtotal'])} | Desc {money(s['discount_total'])} | Total {money(s['total'])}\n",
            )
            items = self.service.get_sale_items(s["id"])
            for it in items:
                promo = f" | Promo:{money(it['promo_line_total'])}" if it["promo_line_total"] is not None else ""
                self.sales_box.insert(
                    "end",
                    f"   - {it['product_name']} x{it['quantity']} | Unit {money(it['unit_price'])} | Orig {money(it['original_line_total'])}{promo}\n",
                )
            self.sales_box.insert("end", "\n")
