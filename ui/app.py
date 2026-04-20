import customtkinter as ctk

from database.schema import initialize_database
from ui.closing_view import ClosingView
from ui.history_view import HistoryView
from ui.product_view import ProductView
from ui.sales_view import SalesView


class KioscoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Kiosco - Gestión de Ventas")
        self.geometry("1220x760")
        ctk.set_appearance_mode("light")

        initialize_database()

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=8, pady=8)

        ventas_tab = self.tabs.add("Ventas")
        productos_tab = self.tabs.add("Productos")
        historial_tab = self.tabs.add("Historial")
        cierre_tab = self.tabs.add("Caja/Cierre")

        self.closing_view = ClosingView(cierre_tab)
        self.closing_view.pack(fill="both", expand=True)

        self.history_view = HistoryView(historial_tab)
        self.history_view.pack(fill="both", expand=True)

        self.sales_view = SalesView(ventas_tab, on_sale_saved=self._refresh_reports)
        self.sales_view.pack(fill="both", expand=True)

        self.product_view = ProductView(productos_tab)
        self.product_view.pack(fill="both", expand=True)

    def _refresh_reports(self):
        self.history_view.refresh()
        self.closing_view.refresh()
