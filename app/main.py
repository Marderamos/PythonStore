from __future__ import annotations
from rich.console import Console 
from rich.table import Table 
from rich.prompt import Prompt, IntPrompt, Confirm
from datetime import datetime
from api_client import fetch_products
from models import Cart, Invoice
from pdf_report import build_invoice_pdf, build_sales_report
from storage import append_invoice_to_csv, load_sales_rows, export_sumary
from utils import generate_invoice_number

console = Console() 

STATE = {
    "Products": [],
    "Cart": Cart()
}

COUPONS = {
    "DESC10": 0.10,
    "DESC20": 0.20
}

def action_sync_products():
    STATE["Products"] = fetch_products(console, use_cache = False)
    console.print(f'[green]Productos cargados:{len(STATE['Products'])}[/green]')
    
    # ALT + SHIFT + FLECHA_DIRECCIONAL_ABAJO 
    # CONTROL + D = Selecciona la palabra y la siguiente
    # Multiples cursores: ALT + click izquierdo

def action_show_products():
    if not STATE["Products"]:
        console.print("[yellow] No hay productos. Primero sincroniza [/yellow]")
        return
    per_page = 8 
    products = STATE["Products"]
    page = 0
    while True:
        start = page * per_page
        end = start + per_page
        subset = products[start:end]
        # if not exist subset
        if not subset:
            console.print("[red]No hay mas productos[/red]")
            break
        table = Table(title=f"Catalogo de productos (pagina: {page + 1})", show_lines = True )
        table.add_column("ID", style = "cyan", justify = "right" )
        table.add_column("Titulo", style = "magenta")
        table.add_column("Categoria", style = "green")
        table.add_column("Precio", style = "yellow", justify = "right")
        
        for p in subset:
            table.add_row(str(p.id), p.title[:50], p.category, f"{p.price:.2f}")
        console.print(table)
        nav = Prompt.ask("(N)ext, (P)rev, (S)alir", choices=["N","P","S"], default="N")
        if nav.upper() == "N": # N == N TRUE
            page += 1
        elif nav.upper() == "P" and page > 0: 
            page -= 1
        else: 
            break
        
def action_add_to_cart():
    if not STATE["Products"]:
        console.print("[yellow]No hay productos. Primero sincroniza[/yellow]")
        return
    # IntPrompt.ask Pide un numero de id al usuario y con el .ask hacemos que detenga la ejecucion hasta que el usuario ingrese un valor
    pid = IntPrompt.ask("ID del producto a agregar", default = 0)
    matches = [
        p # es una variable que represta productos
        for p in STATE["Products"] # Iteramos sobre los productos 
            if p.id == pid # Si el id del producto es igual al pid ingresado por el usuario
        ]
    # si no existe matches (matches = [] / null / False)
    if not matches:
        console.print("[red]Producto no encontrado.[/red]")
        return
    quantity = IntPrompt.ask("Cuantas cantidades quiere", default = 1)
    STATE["Cart"].add(matches[0], quantity)
    console.print("[green]Producto agregado al carrito.[/green]")
    
def action_view_cart():
    cart = STATE["Cart"]
    if cart.is_empty():
        console.print("[yellow]Carrito vacio[/yellow]")
        return
    table = Table(title = "Carrito", show_lines = True)
    table.add_column("ID")
    table.add_column("Título")
    table.add_column("Cantidad", justify="right")
    table.add_column("P.Unit", justify="right")
    table.add_column("Total", justify="right")
    for row in cart.to_rows():
        table.add_row(*row)
    table.add_row("", "", "", "Subtotal:", f"{cart.subtotal:.2f}")
    console.print(table)
    
def action_checkout():
    cart = STATE["Cart"]
    if cart.is_empty():
        console.print("[yellow]No hay items en el carrito[/yellow]")
        return
    # Aplicar cupón opcional
    coupon_code = Prompt.ask("Cupón de descuento (ENTER para omitir)", default="") # cupon_desc10
    discount_rate = 0.0
    if coupon_code:
        discount_rate = COUPONS.get(coupon_code.upper(), 0.0) # .upper() # cupon_desc10 -> CUPON_DESC10
        if discount_rate == 0:
            console.print("[red]Cupón inválido o no reconocido[/red]")
        else:
            console.print(f"[green]Cupón aplicado: {int(discount_rate*100)}%[/green]")
    confirm = Confirm.ask("¿Generar factura?")
    if not confirm:
        return
    invoice = Invoice(
        number=generate_invoice_number(),
        created_at=datetime.now(),
        items=list(cart.items),
        discount_rate=discount_rate,
    )
    pdf_path = build_invoice_pdf(invoice)
    append_invoice_to_csv(invoice)
    console.print(f"[green]Factura generada: {pdf_path}[/green]")
    cart.clear()


def action_sales_history():
    rows = load_sales_rows()
    if not rows:
        console.print("[yellow]No hay ventas registradas[/yellow]")
        return
    table = Table(title="Histórico de Ventas", show_lines=True)
    table.add_column("Fecha")
    table.add_column("Factura")
    table.add_column("Producto")
    table.add_column("Cant", justify="right")
    table.add_column("Total", justify="right")
    for r in rows[-30:]:
        table.add_row(r['Fecha'][:16], r['Numero_factura'], r['Titulo'][:30], r['Cantidad'], r['Total_linea'])
    console.print(table)

# TODO: NOS QUEDAMOS EN LA EXPLICACION DE LAS SIGUIENTES FUNCIONES

def action_sales_report():
    rows = load_sales_rows()
    if not rows:
        console.print("[yellow]No hay ventas registradas[/yellow]")
        return
    total_facturas = len(set(r['Numero_factura'] for r in rows))
    ventas_totales = sum(float(r['Total_linea']) for r in rows)
    resumen = {
        "total_facturas": total_facturas,
        "ventas_totales": ventas_totales,
    }
    export_sumary(resumen)
    pdf_path = build_sales_report(rows, resumen)
    console.print(f"[green]Reporte generado: {pdf_path}[/green]")
    console.print("Resumen exportado a JSON.")


def action_remove_from_cart():
    """Actividad Extra: Eliminar o disminuir cantidad de un producto del carrito."""
    cart = STATE["Cart"]
    if cart.is_empty():
        console.print("[yellow]Carrito vacío[/yellow]")
        return
    pid = IntPrompt.ask("ID del producto a quitar", default=0)
    qty = Prompt.ask("Cantidad a restar (ENTER para quitar todo)", default="")
    quantity = int(qty) if qty.isdigit() else None
    removed = cart.remove(pid, quantity)
    if removed:
        console.print("[green]Producto actualizado/eliminado[/green]")
    else:
        console.print("[red]Producto no encontrado en carrito[/red]")

def show_menu():
    console.print("\n[bold cyan] === MENÚ PRINCIPAL === [/bold cyan] ")
    console.print("1. Sincronizar productos desde API")
    console.print("2. Ver catalogo (paginado)")
    console.print("3. Agregar producto al carrito")
    console.print("4. Ver carrito")
    console.print("5. Generar factura (checkout)")
    console.print("6. Ver historico de ventas?")
    console.print("7. Generar reporte de ventas (PDF)")
    console.print("8. Eliminar o reducir producto del carrito")
    console.print("0. Salir")
    return Prompt.ask("Elige una opción: ", default = "0")

def main():
    console.print("[bold green]Sistema de Facturación - Proyecto Final[/bold green]")
    while True:
        op = show_menu()
        if op == "1":
            action_sync_products()
        elif op == "2":
            action_show_products()
        elif op == "3":
            action_add_to_cart()
        elif op == "4":
            action_view_cart()
        elif op == "5":
            action_checkout()
        elif op == "6":
            action_sales_history()
        elif op == "7":
            action_sales_report()
        elif op == "8":
            action_remove_from_cart()
        elif op == "0":
            console.print("[bold magenta]¡Hasta luego![/bold magenta]")
            break
        else:
            console.print("[red]Opción inválida[/red]")


if __name__ == "__main__":
    main()
