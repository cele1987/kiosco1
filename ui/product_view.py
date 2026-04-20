import customtkinter as ctk
from tkinter import messagebox

from models.product import Product
from services.product_service import ProductService


class ProductView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.service = ProductService()
        self.selected_product_id: int | None = None

        self.search_var = ctk.StringVar()
        self.name_var = ctk.StringVar()
        self.category_var = ctk.StringVar()
        self.cost_var = ctk.StringVar(value="0")
        self.sale_var = ctk.StringVar(value="0")
        self.stock_var = ctk.StringVar(value="0")
        self.code_var = ctk.StringVar()

        self._build_ui()
        self.refresh_products()

    def _build_ui(self):
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=12, pady=12)
        ctk.CTkEntry(top, textvariable=self.search_var, placeholder_text="Buscar...").pack(side="left", padx=6)
        ctk.CTkButton(top, text="Buscar", command=self.refresh_products).pack(side="left", padx=6)
        ctk.CTkButton(top, text="Limpiar", command=self.clear_form).pack(side="left", padx=6)

        content = ctk.CTkFrame(self)
        content.pack(fill="both", expand=True, padx=12, pady=6)

        self.listbox = ctk.CTkTextbox(content, width=420)
        self.listbox.pack(side="left", fill="both", expand=True, padx=6, pady=6)

        form = ctk.CTkFrame(content)
        form.pack(side="left", fill="y", padx=6, pady=6)

        self._labeled_entry(form, "Nombre", self.name_var)
        self._labeled_entry(form, "Categoría", self.category_var)
        self._labeled_entry(form, "Costo", self.cost_var)
        self._labeled_entry(form, "Venta", self.sale_var)
        self._labeled_entry(form, "Stock", self.stock_var)
        self._labeled_entry(form, "Código", self.code_var)

        ctk.CTkButton(form, text="Crear", command=self.create_product).pack(fill="x", pady=4)
        ctk.CTkButton(form, text="Actualizar", command=self.update_product).pack(fill="x", pady=4)
        ctk.CTkButton(form, text="Eliminar", fg_color="#aa3333", command=self.delete_product).pack(fill="x", pady=4)
        ctk.CTkButton(form, text="Cargar por ID", command=self.load_selected_by_id).pack(fill="x", pady=4)

    def _labeled_entry(self, master, label, var):
        ctk.CTkLabel(master, text=label).pack(anchor="w", pady=(4, 0))
        ctk.CTkEntry(master, textvariable=var).pack(fill="x", pady=(0, 4))

    def refresh_products(self):
        products = self.service.list_products(self.search_var.get().strip())
        self.listbox.delete("1.0", "end")
        for p in products:
            self.listbox.insert(
                "end",
                f"ID:{p.id} | {p.name} | Cat:{p.category} | Venta:{p.sale_price:.2f} | Costo:{p.cost_price:.2f} | Stock:{p.stock} | Cod:{p.code or '-'}\n",
            )

    def _build_product_from_form(self, include_id: bool = False) -> Product:
        return Product(
            id=self.selected_product_id if include_id else None,
            name=self.name_var.get().strip(),
            category=self.category_var.get().strip(),
            cost_price=float(self.cost_var.get()),
            sale_price=float(self.sale_var.get()),
            stock=int(self.stock_var.get()),
            code=self.code_var.get().strip() or None,
        )

    def validate_form(self) -> bool:
        if not self.name_var.get().strip() or not self.category_var.get().strip():
            messagebox.showwarning("Validación", "Nombre y categoría son obligatorios.")
            return False
        try:
            float(self.cost_var.get())
            float(self.sale_var.get())
            int(self.stock_var.get())
            return True
        except ValueError:
            messagebox.showerror("Error", "Costo, venta y stock deben ser numéricos.")
            return False

    def create_product(self):
        if not self.validate_form():
            return
        self.service.create_product(self._build_product_from_form())
        self.clear_form()
        self.refresh_products()

    def update_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Atención", "Primero carga un producto por ID.")
            return
        if not self.validate_form():
            return
        self.service.update_product(self._build_product_from_form(include_id=True))
        self.refresh_products()

    def delete_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Atención", "Primero carga un producto por ID.")
            return
        self.service.delete_product(self.selected_product_id)
        self.clear_form()
        self.refresh_products()

    def load_selected_by_id(self):
        value = ctk.CTkInputDialog(text="Ingresa ID de producto", title="Cargar producto").get_input()
        if not value:
            return
        if not value.isdigit():
            messagebox.showwarning("Atención", "ID inválido")
            return
        product = self.service.get_product(int(value))
        if not product:
            messagebox.showinfo("Info", "Producto no encontrado")
            return
        self.selected_product_id = product.id
        self.name_var.set(product.name)
        self.category_var.set(product.category)
        self.cost_var.set(str(product.cost_price))
        self.sale_var.set(str(product.sale_price))
        self.stock_var.set(str(product.stock))
        self.code_var.set(product.code or "")

    def clear_form(self):
        self.selected_product_id = None
        self.name_var.set("")
        self.category_var.set("")
        self.cost_var.set("0")
        self.sale_var.set("0")
        self.stock_var.set("0")
        self.code_var.set("")
