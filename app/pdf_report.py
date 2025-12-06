from __future__ import annotations
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from fpdf import FPDF
from models import CartItem, Invoice

REPORTS_DIR = Path("reports")
LOGO_PATH = Path("assets/logo.png")

# Paleta de colores (R,G,B)
PRIMARY = (30, 30, 120)
SECONDARY = (220, 220, 220)
ACCENT = (240, 100, 30)

class InvoicePDF(FPDF):
    def header(self):
        if LOGO_PATH.exists():
            self.image(str(LOGO_PATH), 10, 8, 25) 
            
        self.set_text_color(30, 30, 120)
        self.set_text_color(*PRIMARY)
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 5, datetime.now().strftime("%Y-%m-%d %H:%M"), ln = 1, align = "R")
        self.ln(5)
        self.set_draw_color(*PRIMARY)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)
        
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120)
        self.cell(0, 10, f'Página {self.page_no()}/{{nb}}', align = "C")
        
    def items_table(self, invoice: Invoice):
        self.set_font("Helvetica", "B", 11)
        self.set_fill_color(*SECONDARY)
        self.set_text_color(255, 255, 255)
        headers = ["ID", "Descripción", "Cant", "P.unit", "Total"]
        widths = [15, 90, 15, 30, 30]
        for h, w in zip(headers, widths):
            self.cell(w, 8, h, border = 0, align = "C", fill = True)
        self.ln()
        self.set_font("Helvetica", size=10)
        self.set_text_color(0)
        fill = False
        for item in invoice.items:
            self.set_fill_color(*SECONDARY)
            self.cell(widths[0], 8, str(item.product.id), fill=fill)
            self.cell(widths[1], 8, item.product.title[:50], fill=fill)
            self.cell(widths[2], 8, str(item.quantity), align="C", fill=fill)
            self.cell(widths[3], 8, f"{item.product.price:.2f}", align="R", fill=fill)
            self.cell(widths[4], 8, f"{item.total:.2f}", align="R", fill=fill)
            self.ln()
            fill = not fill

    def totals_section(self, invoice: Invoice):
        self.ln(4)
        x = 120
        self.set_xy(x, self.get_y())
        self.set_font("Helvetica", size=10)
        self.cell(40, 6, "Subtotal:", align="R")
        self.cell(30, 6, f"{invoice.subTotal:.2f}", align="R")
        self.ln(6)
        # Mostrar descuento si aplica
        if invoice.discount_rate > 0:
            self.set_xy(x, self.get_y())
            self.cell(40, 6, f"Descuento ({int(invoice.discount_rate*100)}%):", align="R")
            self.cell(30, 6, f"-{invoice.discount or 0.0:.2f}", align="R")
            self.ln(6)
        self.set_xy(x, self.get_y())
        self.cell(40, 6, f"Base imponible:", align="R")
        self.cell(30, 6, f"{invoice.taxable_base or 0.0:.2f}", align="R")
        self.ln(6)
        self.set_xy(x, self.get_y())
        self.cell(40, 6, f"Impuesto ({int(invoice.tax_rate*100)}%):", align="R")
        self.cell(30, 6, f"{invoice.tax or 0.0:.2f}", align="R")
        self.ln(6)
        self.set_xy(x, self.get_y())
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*ACCENT)
        self.cell(40, 8, "TOTAL:", align="R")
        self.cell(30, 8, f"{invoice.total or 0.0:.2f}", align="R")
        self.set_text_color(0)

    def build(self, invoice: Invoice, out_path: Path):
        self.alias_nb_pages()
        self.add_page()
        # Datos de cliente ficticios
        self.set_font("Helvetica", size=10)
        self.cell(0, 5, f"Factura #: {invoice.number}", ln=1)
        self.cell(0, 5, f"Fecha: {invoice.created_at.strftime('%Y-%m-%d %H:%M')}", ln=1)
        self.cell(0, 5, "Cliente: Consumidor Final", ln=1)
        self.ln(4)
        self.items_table(invoice)
        self.totals_section(invoice)
        self.ln(10)
        self.set_font("Helvetica", "I", 9)
        self.multi_cell(0, 5, "Gracias por su compra. Esta factura es un documento generado automáticamente.")
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        self.output(str(out_path))


def build_invoice_pdf(invoice: Invoice) -> Path:
    filename = f"factura_{invoice.number}.pdf"
    out_path = REPORTS_DIR / filename
    pdf = InvoicePDF()
    pdf.build(invoice, out_path)
    return out_path


class SalesReportPDF(FPDF):
    def header(self):
        if LOGO_PATH.exists():
            self.image(str(LOGO_PATH), 10, 8, 25)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(*PRIMARY)
        self.cell(0, 10, "REPORTE DE VENTAS", ln=1, align="R")
        self.set_font("Helvetica", size=10)
        self.cell(0, 5, datetime.now().strftime("%Y-%m-%d %H:%M"), ln=1, align="R")
        self.ln(5)

    def build(self, rows: List[Dict[str, Any]], resumen: Dict[str, Any], out_path: Path):
        self.add_page()
        self.set_font("Helvetica", size=11)
        self.cell(0, 6, f"Total Facturas: {resumen['total_facturas']}", ln=1)
        self.cell(0, 6, f"Ventas Totales: {resumen['ventas_totales']:.2f}", ln=1)
        self.ln(4)
        # Tabla simple
        headers = ["Fecha", "Factura", "Producto", "Cant.", "Total"]
        widths = [38, 25, 70, 15, 30]
        self.set_font("Helvetica", "B", 10)
        for h, w in zip(headers, widths):
            self.cell(w, 7, h, border=1, align="C")
        self.ln()
        self.set_font("Helvetica", size=9)
        for r in rows[:40]:  # Limitar para ejemplo
            self.cell(widths[0], 6, r['Fecha'][:16])
            self.cell(widths[1], 6, r['Numero_factura'])
            self.cell(widths[2], 6, r['Titulo'][:25])
            self.cell(widths[3], 6, r['Cantidad'], align="C")
            self.cell(widths[4], 6, r['Total_linea'], align="R")
            self.ln()
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        self.output(str(out_path))


def build_sales_report(rows: List[Dict[str, Any]], resumen: Dict[str, Any]) -> Path:
    out_path = REPORTS_DIR / "reporte_ventas.pdf"
    pdf = SalesReportPDF()
    pdf.build(rows, resumen, out_path)
    return out_path


