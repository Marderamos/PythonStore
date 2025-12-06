# AI Agent Instructions for PythonStore

## Project Overview

**PythonStore** is a Python CLI-based e-commerce sales and invoicing application. It fetches products from the Fake Store API, manages a shopping cart, processes transactions, applies discounts, and generates PDF invoices and CSV sales reports.

**Key Architecture**: Model-View-Controller pattern with a stateful global STATE dict managing products and cart. CLI driven by Rich library, data persistence via CSV and JSON.

## Core Components & Data Flow

### 1. **Models Layer** (`app/models.py`)
- `Product`: Represents catalog items from API (id, title, category, price, description)
- `CartItem`: Wraps Product with quantity; has `total` property (price × quantity)
- `Cart`: Container for CartItems; methods: `add()`, `remove()`, `is_empty()`, `clear()`, `subtotal` property, `to_rows()` generator
- `Invoice`: Finalized transaction with number, created_at, items list, tax_rate (16% IVA fixed), discount_rate

**Important**: Cart deduplicates products—adding existing product increases quantity. Use `list()` when modifying collections during iteration.

### 2. **API Client** (`app/api_client.py`)
- `fetch_products()`: Downloads from https://fakestoreapi.com/products or loads cache
- Cache stored in `data/products_cache.json`; uses `Path.exists()` not `CACHE_PATH.exist()` (note: codebase has a bug here)
- Returns List[Product]

### 3. **Storage & Persistence** (`app/storage.py`)
- **CSV**: `data/ventas.csv` appends invoice line-items (one row per CartItem)
- **JSON**: `data/resumen.json` stores summary data via `export_sumary()`
- Headers: [Fecha, Numero_factura, Producto_id, Titulo, Cantidad, Precio unitario, Total_linea]
- CSV auto-creates parent dirs; append mode with header check on first write

### 4. **PDF Reports** (`app/pdf_report.py`)
- `InvoicePDF` class extends `fpdf.FPDF`
- Color scheme: PRIMARY (dark blue), SECONDARY (light gray), ACCENT (orange)
- Methods: `items_table()`, `totals_section()`, `build()` with header/footer
- Renders invoice with items, subtotal, discount (if applied), tax, total
- Output goes to `reports/` directory

### 5. **CLI & Main Loop** (`app/main.py`)
- Rich Console for styled terminal UI
- STATE dict: `{"Products": [], "Cart": Cart()}`
- COUPONS dict: hardcoded discount codes (DESC10→10%, DESC20→20%)
- Action functions: `action_sync_products()`, `action_show_products()`, `action_add_to_cart()`, `action_view_cart()`, `action_checkout()`
- Pagination: 8 products per page with N/P/S navigation

### 6. **Utilities** (`app/utils.py`)
- `generate_invoice_number()`: Timestamp format (YYYYMMDDHHmmss-RNN) where RNN is random 100-999

## Critical Patterns & Conventions

### State Management
- All products and cart state stored in module-level STATE dict
- Cart remains in memory until explicitly cleared by `action_checkout()`
- No database; entirely in-memory + file persistence

### Data Calculations
- `Invoice.subTotal`: Sum of all CartItem.total values
- `Invoice.taxable_base`: subTotal - (subTotal × discount_rate)
- `Invoice.tax`: taxable_base × tax_rate (16% IVA)
- `Invoice.total`: taxable_base + tax

### CSV Writing Pattern
```python
file_exist = VENTAS_CSV.exists()
with VENTAS_CSV.open("a", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    if not file_exist: 
        writer.writerow(CSV_HEADERS)  # Header on first write only
```

### Rich Formatting
- Inline styling: `[color]text[/color]` syntax (green, red, yellow, cyan, magenta)
- Tables use `Table` class with columns and rows
- Input: `Prompt.ask()` for strings, `IntPrompt.ask()` for integers, `Confirm.ask()` for boolean

## Known Issues & Gotchas

1. **API Cache Bug**: `CACHE_PATH.exist()` should be `CACHE_PATH.exists()` (Path method is `exists()`, not `exist()`)
2. **Invoice Properties**: Fields like `subTotal`, `taxable_base`, `tax`, `discount` are referenced in PDF but not defined in Invoice dataclass—add these as properties or during checkout
3. **Missing Checkout Logic**: `action_checkout()` is incomplete in main.py; must:
   - Apply coupon if user enters code
   - Create Invoice object with discount_rate
   - Call PDF and CSV persistence
   - Clear cart

## Development Workflows

### Running the Application
```powershell
cd app
python main.py
```

### Dependencies
- `requests`: API calls
- `rich`: CLI formatting
- `fpdf2`: PDF generation
- `python-dotenv`: Environment variables (prepared for, not actively used)

### Adding New Features
1. **New Product Data**: Extend `Product` dataclass (no migration needed—cache resets)
2. **New Discount Logic**: Add entries to COUPONS dict or implement coupon validation function
3. **New Reports**: Add methods to `InvoicePDF` or create new report class in `pdf_report.py`
4. **New Storage Format**: Follow `storage.py` pattern with Path checks and encoding="utf-8"

## File Organization

```
app/
├── main.py          # CLI entry point, action handlers, STATE management
├── models.py        # Data classes: Product, Cart, CartItem, Invoice
├── api_client.py    # External API integration
├── storage.py       # CSV/JSON persistence
├── pdf_report.py    # PDF generation
├── utils.py         # Helper functions (invoice numbering)
├── data/            # Caches & persisted data (products_cache.json, ventas.csv, resumen.json)
└── reports/         # PDF output directory
```

## Code Style Notes

- Type hints: `from __future__ import annotations` for forward references
- Dataclasses over custom __init__; use `@property` for computed values
- Generator functions (yield) for large result sets (e.g., `Cart.to_rows()`)
- Path handling: Always use `Path` from pathlib, mkdir with `parents=True, exist_ok=True`
- CSV/JSON: Always specify `encoding="utf-8"`
