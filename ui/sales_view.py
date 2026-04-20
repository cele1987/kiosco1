import customtkinter as ctk
from tkinter import messagebox

from models.cart import CartItem
from services.product_service import ProductService
from services.sales_service import SalesService
from utils.formatters import money


PAYMENT_METHODS = ["efectivo", "tarjeta débito", "tarjeta crédito", "transferencia", "QR"]


class SalesView(ctk.CTkFrame):
    def __init__(self, master, on_sale_saved=None):
        super().__init__(master)
        self.product_service = ProductService()
        self.sales_service = SalesService()
        self.on_sale_saved = on_sale_saved

        self.cart: list[CartItem] = []
        self.selected_product_id: int | None = None

        self.search_var = ctk.StringVar()
        self.qty_var = ctk.StringVar(value="1")
        self.promo_total_var = ctk.StringVar(value="")

        self.payment_type_var = ctk.StringVar(value="efectivo")
        self.cash_received_var = ctk.StringVar(value="0")
        self.single_payment_amount_var = ctk.StringVar(value="0")

        self.mixed_rows: list[dict] = []
        self._last_total = 0.0

        self._build_ui()
        self.payment_type_var.trace_add("write", self._on_payment_type_change)
        self.refresh_product_list()
        self.render_cart()
        self._on_payment_type_change()

    def _build_ui(self):
        left = ctk.CTkFrame(self)
        left.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        search_row = ctk.CTkFrame(left)
        search_row.pack(fill="x")
        ctk.CTkEntry(search_row, textvariable=self.search_var, placeholder_text="Buscar producto...").pack(side="left", fill="x", expand=True, padx=4)
        ctk.CTkButton(search_row, text="Buscar", command=self.refresh_product_list).pack(side="left", padx=4)

        self.product_box = ctk.CTkTextbox(left, height=220)
        self.product_box.pack(fill="both", expand=True, pady=8)

        actions = ctk.CTkFrame(left)
        actions.pack(fill="x")
        ctk.CTkLabel(actions, text="ID producto").grid(row=0, column=0, padx=4)
        self.product_id_entry = ctk.CTkEntry(actions, width=80)
        self.product_id_entry.grid(row=0, column=1, padx=4)
        ctk.CTkLabel(actions, text="Cantidad").grid(row=0, column=2, padx=4)
        ctk.CTkEntry(actions, textvariable=self.qty_var, width=80).grid(row=0, column=3, padx=4)
        ctk.CTkButton(actions, text="Agregar", command=self.add_to_cart).grid(row=0, column=4, padx=4)

        right = ctk.CTkFrame(self)
        right.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(right, text="Carrito", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w")
        self.cart_box = ctk.CTkTextbox(right, height=260)
        self.cart_box.pack(fill="both", expand=True, pady=6)

        edit_row = ctk.CTkFrame(right)
        edit_row.pack(fill="x", pady=4)
        ctk.CTkButton(edit_row, text="Editar cant.", command=self.edit_quantity).pack(side="left", padx=4)
        ctk.CTkButton(edit_row, text="Eliminar", fg_color="#aa3333", command=self.remove_item).pack(side="left", padx=4)

        promo_row = ctk.CTkFrame(right)
        promo_row.pack(fill="x", pady=4)
        ctk.CTkLabel(promo_row, text="Promo manual (total línea)").pack(side="left", padx=4)
        ctk.CTkEntry(promo_row, textvariable=self.promo_total_var, width=120).pack(side="left", padx=4)
        ctk.CTkButton(promo_row, text="Aplicar promo", command=self.apply_manual_promo).pack(side="left", padx=4)

        totals = ctk.CTkFrame(right)
        totals.pack(fill="x", pady=6)
        self.subtotal_lbl = ctk.CTkLabel(totals, text="Subtotal: $0.00")
        self.subtotal_lbl.pack(anchor="w")
        self.discount_lbl = ctk.CTkLabel(totals, text="Descuentos: $0.00")
        self.discount_lbl.pack(anchor="w")
        self.total_lbl = ctk.CTkLabel(totals, text="Total final: $0.00", font=ctk.CTkFont(size=16, weight="bold"))
        self.total_lbl.pack(anchor="w")

        payment = ctk.CTkFrame(right)
        payment.pack(fill="x", pady=6)
        ctk.CTkLabel(payment, text="Método de pago").grid(row=0, column=0, sticky="w", padx=4)
        ctk.CTkOptionMenu(payment, values=PAYMENT_METHODS + ["pago mixto"], variable=self.payment_type_var).grid(row=0, column=1, padx=4)
        ctk.CTkLabel(payment, text="Monto recibido (efectivo)").grid(row=1, column=0, sticky="w", padx=4)
        self.cash_received_entry = ctk.CTkEntry(payment, textvariable=self.cash_received_var, width=120)
        self.cash_received_entry.grid(row=1, column=1, padx=4)
        ctk.CTkLabel(payment, text="Monto (pago simple)").grid(row=2, column=0, sticky="w", padx=4)
        self.single_payment_entry = ctk.CTkEntry(payment, textvariable=self.single_payment_amount_var, width=120)
        self.single_payment_entry.grid(row=2, column=1, padx=4)

        self.mixed_payment_frame = ctk.CTkFrame(right)
        self.mixed_payment_frame.pack(fill="x", pady=6)
        ctk.CTkLabel(self.mixed_payment_frame, text="Pago mixto", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=6, pady=(6, 2))
        ctk.CTkButton(self.mixed_payment_frame, text="+ Agregar método", command=self.add_mixed_payment_row).pack(anchor="w", padx=6, pady=4)
        self.mixed_rows_container = ctk.CTkFrame(self.mixed_payment_frame)
        self.mixed_rows_container.pack(fill="x", padx=6, pady=4)
        self.mixed_summary_lbl = ctk.CTkLabel(self.mixed_payment_frame, text="Suma pagos: $0.00")
        self.mixed_summary_lbl.pack(anchor="w", padx=6, pady=(2, 6))

        ctk.CTkButton(right, text="Cobrar", height=40, command=self.checkout).pack(fill="x", pady=8)

    def _on_payment_type_change(self, *_):
        method = self.payment_type_var.get()
        is_cash = method == "efectivo"
        is_mixed = method == "pago mixto"

        self.cash_received_entry.configure(state="normal" if is_cash else "disabled")
        self.single_payment_entry.configure(state="disabled" if is_cash or is_mixed else "normal")

        if is_mixed:
            self.mixed_payment_frame.pack(fill="x", pady=6)
            if not self.mixed_rows:
                self.add_mixed_payment_row()
        else:
            self.mixed_payment_frame.pack_forget()

    def add_mixed_payment_row(self):
        row_frame = ctk.CTkFrame(self.mixed_rows_container)
        row_frame.pack(fill="x", pady=2)

        method_var = ctk.StringVar(value=PAYMENT_METHODS[0])
        amount_var = ctk.StringVar(value="0")

        option = ctk.CTkOptionMenu(row_frame, values=PAYMENT_METHODS, variable=method_var, width=170)
        option.pack(side="left", padx=4)
        amount_entry = ctk.CTkEntry(row_frame, textvariable=amount_var, width=120, placeholder_text="Monto")
        amount_entry.pack(side="left", padx=4)
        ctk.CTkButton(
            row_frame,
            text="Quitar",
            width=70,
            fg_color="#aa3333",
            command=lambda: self.remove_mixed_payment_row(row_data),
        ).pack(side="left", padx=4)

        row_data = {
            "frame": row_frame,
            "method_var": method_var,
            "amount_var": amount_var,
        }
        self.mixed_rows.append(row_data)

        amount_var.trace_add("write", lambda *_: self.update_mixed_payment_summary())
        method_var.trace_add("write", lambda *_: self.update_mixed_payment_summary())
        self.update_mixed_payment_summary()

    def remove_mixed_payment_row(self, row_data: dict):
        if len(self.mixed_rows) <= 1:
            messagebox.showwarning("Atención", "Debe quedar al menos un método en pago mixto.")
            return
        row_data["frame"].destroy()
        self.mixed_rows.remove(row_data)
        self.update_mixed_payment_summary()

    def _mixed_total(self) -> float:
        total = 0.0
        for row in self.mixed_rows:
            raw = row["amount_var"].get().strip()
            if not raw:
                continue
            try:
                total += float(raw)
            except ValueError:
                return -1.0
        return total

    def update_mixed_payment_summary(self):
        mixed_total = self._mixed_total()
        if mixed_total < 0:
            self.mixed_summary_lbl.configure(text="Suma pagos: monto inválido", text_color="#aa3333")
            return

        diff = round(mixed_total - self._last_total, 2)
        if round(mixed_total, 2) == round(self._last_total, 2):
            color = "#228b22"
            extra = "(OK)"
        elif diff < 0:
            color = "#aa3333"
            extra = f"(faltan {money(abs(diff))})"
        else:
            color = "#aa3333"
            extra = f"(sobran {money(diff)})"

        self.mixed_summary_lbl.configure(text=f"Suma pagos: {money(mixed_total)} {extra}", text_color=color)

    def refresh_product_list(self):
        products = self.product_service.list_products(self.search_var.get().strip())
        self.product_box.delete("1.0", "end")
        for p in products:
            low = " ⚠ STOCK BAJO" if p.stock <= 3 else ""
            self.product_box.insert(
                "end", f"ID:{p.id} | {p.name} | {money(p.sale_price)} | Stock:{p.stock}{low}\n"
            )

    def add_to_cart(self):
        pid = self.product_id_entry.get().strip()
        if not pid.isdigit():
            messagebox.showwarning("Atención", "ID inválido")
            return
        product = self.product_service.get_product(int(pid))
        if not product:
            messagebox.showerror("Error", "Producto no encontrado")
            return
        qty = int(self.qty_var.get())
        if qty <= 0:
            messagebox.showwarning("Atención", "Cantidad inválida")
            return
        if qty > product.stock:
            messagebox.showerror("Stock", "No hay stock suficiente")
            return

        existing = next((i for i in self.cart if i.product_id == product.id), None)
        if existing:
            new_qty = existing.quantity + qty
            if new_qty > product.stock:
                messagebox.showwarning("Stock", "Supera stock disponible")
                return
            existing.quantity = new_qty
            existing.stock_available = product.stock
        else:
            self.cart.append(
                CartItem(
                    product_id=product.id,
                    product_name=product.name,
                    quantity=qty,
                    unit_price=product.sale_price,
                    cost_price=product.cost_price,
                    stock_available=product.stock,
                )
            )
        self.render_cart()

    def _ask_index(self) -> int | None:
        value = ctk.CTkInputDialog(text="Ingresa índice de línea (1,2,3...)", title="Seleccionar línea").get_input()
        if not value or not value.isdigit():
            return None
        idx = int(value) - 1
        if idx < 0 or idx >= len(self.cart):
            return None
        return idx

    def edit_quantity(self):
        idx = self._ask_index()
        if idx is None:
            return
        new_qty_text = ctk.CTkInputDialog(text="Nueva cantidad", title="Editar").get_input()
        if not new_qty_text or not new_qty_text.isdigit():
            return
        new_qty = int(new_qty_text)
        item = self.cart[idx]
        if new_qty <= 0 or new_qty > item.stock_available:
            messagebox.showwarning("Atención", "Cantidad fuera de rango")
            return
        item.quantity = new_qty
        if item.promo_total and item.promo_total > item.original_total:
            item.promo_total = item.original_total
        self.render_cart()

    def remove_item(self):
        idx = self._ask_index()
        if idx is None:
            return
        self.cart.pop(idx)
        self.render_cart()

    def apply_manual_promo(self):
        idx = self._ask_index()
        if idx is None:
            return
        try:
            promo_total = float(self.promo_total_var.get())
        except ValueError:
            messagebox.showwarning("Atención", "Monto promocional inválido")
            return
        item = self.cart[idx]
        if promo_total <= 0 or promo_total > item.original_total:
            messagebox.showwarning("Atención", "La promo debe ser >0 y <= total original")
            return
        item.promo_total = promo_total
        item.promo_note = "Promoción manual"
        self.render_cart()

    def totals(self):
        subtotal = sum(i.original_total for i in self.cart)
        discount = sum(i.discount_amount for i in self.cart)
        total = sum(i.line_total for i in self.cart)
        return subtotal, discount, total

    def render_cart(self):
        self.cart_box.delete("1.0", "end")
        for idx, item in enumerate(self.cart, start=1):
            promo_info = f" | Promo:{money(item.promo_total)}" if item.promo_total else ""
            self.cart_box.insert(
                "end",
                f"{idx}) {item.product_name} x{item.quantity} | P.Unit {money(item.unit_price)} | Línea {money(item.line_total)}{promo_info}\n",
            )
        subtotal, discount, total = self.totals()
        self._last_total = total
        self.subtotal_lbl.configure(text=f"Subtotal: {money(subtotal)}")
        self.discount_lbl.configure(text=f"Descuentos: {money(discount)}")
        self.total_lbl.configure(text=f"Total final: {money(total)}")
        self.update_mixed_payment_summary()

    def _build_mixed_payments(self, total: float) -> list[dict] | None:
        payments: list[dict] = []
        for row in self.mixed_rows:
            raw_amount = row["amount_var"].get().strip()
            method = row["method_var"].get().strip()
            if method not in PAYMENT_METHODS:
                messagebox.showwarning("Atención", "Hay un método de pago inválido.")
                return None
            try:
                amount = float(raw_amount)
            except ValueError:
                messagebox.showwarning("Atención", "Hay montos inválidos en pago mixto.")
                return None
            if amount <= 0:
                messagebox.showwarning("Atención", "Todos los montos de pago mixto deben ser mayores a 0.")
                return None
            payments.append({"method": method, "amount": amount})

        if round(sum(p["amount"] for p in payments), 2) != round(total, 2):
            messagebox.showerror("Error", "La suma de pagos no coincide con el total de la venta.")
            return None
        return payments

    def _build_payments(self, total: float) -> list[dict] | None:
        method = self.payment_type_var.get()

        if method == "pago mixto":
            return self._build_mixed_payments(total)

        if method == "efectivo":
            received = float(self.cash_received_var.get())
            if received < total:
                messagebox.showerror("Error", "Monto insuficiente")
                return None
            change = received - total
            messagebox.showinfo("Vuelto", f"Vuelto: {money(change)}")
            return [{"method": "efectivo", "amount": total}]

        amount = float(self.single_payment_amount_var.get())
        if round(amount, 2) != round(total, 2):
            messagebox.showwarning("Atención", "El monto debe coincidir con el total")
            return None
        return [{"method": method, "amount": amount}]

    def checkout(self):
        if not self.cart:
            messagebox.showwarning("Atención", "Carrito vacío")
            return
        subtotal, discount, total = self.totals()
        try:
            payments = self._build_payments(total)
        except ValueError:
            messagebox.showwarning("Atención", "Montos inválidos")
            return
        if not payments:
            return

        try:
            self.sales_service.finalize_sale(self.cart, payments)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        messagebox.showinfo("Venta", f"Venta guardada. Total {money(total)} (Desc: {money(discount)})")
        self.cart.clear()
        self.refresh_product_list()
        self.render_cart()
        if self.on_sale_saved:
            self.on_sale_saved()
