from datetime import date

import customtkinter as ctk

from services.sales_service import SalesService
from utils.formatters import money


class ClosingView(ctk.CTkFrame):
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
        ctk.CTkButton(row, text="Actualizar", command=self.refresh).pack(side="left", padx=4)

        self.summary_box = ctk.CTkTextbox(self)
        self.summary_box.pack(fill="both", expand=True, padx=10, pady=10)

    def refresh(self):
        totals, by_method = self.service.get_daily_summary(self.date_var.get().strip())
        self.summary_box.delete("1.0", "end")
        self.summary_box.insert("end", f"Resumen del día {self.date_var.get()}\n\n")
        self.summary_box.insert("end", f"Total vendido: {money(totals['total_sold'])}\n")
        self.summary_box.insert("end", f"Cantidad de ventas: {totals['sales_count']}\n")
        self.summary_box.insert("end", f"Descuentos aplicados: {money(totals['discounts'])}\n")
        self.summary_box.insert("end", f"Costo total vendido: {money(totals['total_cost'])}\n")
        self.summary_box.insert("end", f"Ganancia bruta estimada: {money(totals['gross_profit'])}\n\n")
        self.summary_box.insert("end", "Totales por método:\n")
        if not by_method:
            self.summary_box.insert("end", " - Sin pagos\n")
        for row in by_method:
            self.summary_box.insert("end", f" - {row['method']}: {money(row['amount'])}\n")
