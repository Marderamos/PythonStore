from __future__ import annotations
import csv
import json 
from datetime import datetime
from pathlib import Path
from typing import Iterable, Dict, Any
from models import Invoice

VENTAS_CSV = Path("data/ventas.csv")
RESUMEN_JSON = Path("data/resumen.json")

CSV_HEADERS = [
    "Fecha",
    "Numero_factura",
    "Producto_id",
    "Titulo",
    "Cantidad",
    "Precio unitario",
    "Total_linea"
]

def append_invoice_to_csv(invoice: Invoice):
    VENTAS_CSV.parent.mkdir(parents = True, exist_ok = True)
    file_exist = VENTAS_CSV.exists()
    with VENTAS_CSV.open("a", newline = "", encoding = "utf-8") as f:
        writer = csv.writer(f)
        if not file_exist: 
            writer.writerow(CSV_HEADERS)
        # Write headers
        # Fecha, Numero_factura, Producto_id, Titulo, Cantidad, Precio unitario, Total_linea
        for item in invoice.items:
        # 2025-08-14 21:46:32, # 20250814214632-101, 1, "Producto A", 2, 10.00, 20.00
            writer.writerow(
                [
                    datetime.now().isoformat(timespec = "seconds"),
                    invoice.number,
                    item.product.id,
                    item.product.title,
                    item.quantity,
                    f"{item.product.price:.2f}",
                    f"{item.total:.2f}",
                ]
            )
            
def export_sumary(data: Dict[str, Any]):
    RESUMEN_JSON.parent.mkdir(parents = True, exist_ok = True)
    RESUMEN_JSON.write_text(json.dumps(data, indent = 2), encoding = "utf-8")
    
def load_sales_rows() -> Iterable[Dict[str, Any]]:
    if not VENTAS_CSV.exists():
        return []
    with VENTAS_CSV.open("r", newline = "",encoding = "utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)