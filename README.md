# Kiosco App (Windows Desktop)

Aplicación de kiosco para escritorio, pensada para uso real en negocio pequeño.

## Stack
- Python
- CustomTkinter
- SQLite
- PyInstaller

## Estado actual
Primera versión funcional con arquitectura modular.

## Estructura del proyecto

```text
kiosco1/
├── main.py
├── requirements.txt
├── build_exe.bat
├── database/
│   ├── connection.py
│   └── schema.py
├── models/
│   ├── product.py
│   └── cart.py
├── services/
│   ├── product_service.py
│   └── sales_service.py
├── ui/
│   ├── app.py
│   ├── sales_view.py
│   ├── product_view.py
│   ├── history_view.py
│   └── closing_view.py
└── utils/
    └── formatters.py
```

## Módulos funcionales implementados

### 1) Ventas
- Pantalla principal de ventas.
- Búsqueda de productos por nombre/categoría/código.
- Carrito con:
  - cantidad por línea,
  - subtotal por línea,
  - edición de cantidad,
  - eliminación de línea.
- Totales de venta:
  - subtotal,
  - descuentos,
  - total final.

### 2) Productos (CRUD)
Cada producto guarda:
- nombre,
- categoría,
- precio de costo,
- precio de venta,
- stock,
- código opcional.

Operaciones:
- crear,
- listar,
- editar,
- eliminar.

### 3) Promociones
- Promoción manual por línea (precio promocional total para la línea).
- Se guardan:
  - precio original,
  - precio promocional,
  - descuento aplicado.
- Queda preparada la tabla/estructura para promociones automáticas por cantidad a futuro.

### 4) Métodos de pago
Soportados:
- efectivo,
- tarjeta débito,
- tarjeta crédito,
- transferencia,
- QR,
- pago mixto.

### 5) Efectivo
- Ingreso de monto recibido.
- Cálculo automático de vuelto.

### 6) Pago mixto
- División entre dos o más métodos.
- Validación de que la suma coincida exactamente con el total de la venta.

### 7) Stock
- Descuento automático de stock al cerrar venta.
- Alerta visual de stock bajo.
- Bloqueo de venta si no hay stock suficiente.

### 8) Historial de ventas
Se registra por venta:
- fecha/hora,
- productos,
- cantidades,
- precio unitario,
- promociones,
- descuento total,
- total final,
- método(s) de pago.

### 9) Caja / cierre diario
Resumen por fecha:
- total vendido,
- cantidad de ventas,
- total por método de pago,
- descuentos,
- costo total vendido,
- ganancia bruta estimada.

## Base de datos (SQLite)
La DB se crea automáticamente al iniciar la app (`kiosco.db`) si no existe.

Tablas principales:
- `products`
- `sales`
- `sale_items`
- `sale_payments`
- `promotions`

## Cómo ejecutar

### Requisitos
- Python 3.11+ recomendado

### Instalación
```bash
pip install -r requirements.txt
```

### Ejecutar en desarrollo
```bash
python main.py
```

## Generar .exe (Windows)

```bat
build_exe.bat
```

Esto ejecuta:
```bat
pyinstaller --noconfirm --onefile --windowed --name kiosco_app main.py
```

El ejecutable se genera en `dist/`.

## Notas
- La UI está optimizada para flujo rápido (funcional primero).
- El código está separado por capas para escalar nuevas reglas de negocio.
- Próxima mejora sugerida: formulario más guiado para pago mixto (en vez de múltiples diálogos).
