# PythonStore

A Python CLI-based e-commerce sales and invoicing application that fetches products from the Fake Store API, manages shopping carts, processes transactions, applies discounts, and generates PDF invoices and CSV sales reports.

## Features

- 🛍️ **Product Catalog**: Browse products from Fake Store API with pagination
- 🛒 **Shopping Cart**: Add/remove products with quantity management
- 💰 **Discount Codes**: Apply coupon codes (DESC10, DESC20) for discounts
- 📄 **Invoice Generation**: Automatic PDF invoice creation with tax calculations
- 📊 **Sales Reports**: CSV export and JSON summaries of all transactions
- 💾 **Smart Caching**: Local JSON cache for API responses to reduce network calls
- 🎨 **Rich CLI**: Beautiful terminal UI with styled tables and colors

## Requirements

- Python 3.13 or higher
- Poetry (for dependency management)

## Dependencies

- `requests` (>=2.32.4) - HTTP client for API calls
- `rich` (>=14.1.0) - CLI formatting and styled output
- `fpdf2` (>=2.8.3) - PDF generation
- `python-dotenv` (>=1.1.1) - Environment variable management

## Installation

1. Clone or navigate to the project directory:
```bash
cd Final-Project
```

2. Install dependencies with Poetry:
```bash
poetry install
```

## Usage

### Running the Application

From the `app` directory:
```powershell
cd app
python main.py
```

### Main Menu Actions

1. **Sync Products**: Download products from Fake Store API (or use cache)
2. **Show Products**: Browse catalog with pagination (8 products per page)
   - Use `N` to go to next page
   - Use `P` to go to previous page
   - Use `S` to exit
3. **Add to Cart**: Add products by ID with quantity
4. **View Cart**: Display cart items with subtotal
5. **Checkout**: Complete purchase, apply discount code, generate invoice and report

### Available Discount Codes

- `DESC10` - 10% discount
- `DESC20` - 20% discount

## Project Structure

```
Final-Project/
├── app/
│   ├── main.py              # CLI entry point and action handlers
│   ├── models.py            # Data classes (Product, Cart, CartItem, Invoice)
│   ├── api_client.py        # Fake Store API integration with caching
│   ├── storage.py           # CSV and JSON persistence
│   ├── pdf_report.py        # PDF invoice generation
│   ├── utils.py             # Helper functions (invoice numbering)
│   ├── __pycache__/         # Python cache directory
│   ├── data/                # Data storage
│   │   ├── products_cache.json    # Cached API products
│   │   ├── ventas.csv             # Sales records
│   │   └── resumen.json           # Sales summary
│   └── reports/             # Generated PDF invoices
├── pyproject.toml           # Project metadata and dependencies
├── poetry.lock              # Locked dependency versions
└── README.md                # This file
```

## Data Flow

```
Fake Store API
     ↓
API Client (with caching)
     ↓
Product List
     ↓
Shopping Cart
     ↓
Checkout
     ↓
Invoice Creation
     ↓
PDF + CSV Output
```

## Tax & Pricing

- **Tax Rate**: 16% IVA (fixed)
- **Discount Application**: Applied to subtotal before tax calculation
- **Formula**:
  - Subtotal = Sum of (product price × quantity)
  - Taxable Base = Subtotal - (Subtotal × discount_rate)
  - Tax = Taxable Base × 0.16
  - Total = Taxable Base + Tax

## Invoice Number Format

Invoices are numbered with format: `YYYYMMDDHHmmss-RNN`
- `YYYYMMDDHHMMSS`: Current date and time
- `RNN`: Random number from 100-999

Example: `20250814214632-347`

## Output Files

### CSV Sales Report (`data/ventas.csv`)

Records all line items from invoices with columns:
- Fecha (Date)
- Numero_factura (Invoice Number)
- Producto_id (Product ID)
- Titulo (Product Title)
- Cantidad (Quantity)
- Precio unitario (Unit Price)
- Total_linea (Line Total)

### JSON Summary (`data/resumen.json`)

Contains aggregated sales data and summary information.

### PDF Invoices (`reports/`)

Individual PDF invoice files with:
- Invoice number and date
- Line item table (Product ID, Description, Quantity, Unit Price, Total)
- Subtotal calculation
- Discount amount (if applied)
- Taxable base
- Tax amount (16% IVA)
- Grand total

## Known Issues

1. **API Cache Bug**: `CACHE_PATH.exist()` should be `CACHE_PATH.exists()` in `api_client.py`
2. **Invoice Properties**: Some properties referenced in PDF generation may need implementation

## Development Notes

### Adding New Features

- **New Discount Codes**: Add to `COUPONS` dict in `main.py`
- **New Product Fields**: Extend `Product` dataclass in `models.py`
- **New Report Formats**: Add methods to `InvoicePDF` or create new report class
- **Custom Storage**: Follow the CSV pattern in `storage.py` with UTF-8 encoding

### Code Style

- Type hints with `from __future__ import annotations`
- Dataclasses for models with `@property` for computed values
- Generator functions (yield) for large datasets
- Always use `pathlib.Path` for file operations
- UTF-8 encoding for all file I/O

## License

MIT License - See LICENSE file for details

## Author

Marlet Palomera (marletramos10@gmail.com)

## Support

For issues or questions, please check the `.github/copilot-instructions.md` file for detailed architecture and implementation patterns.
