"""Cliente de la Fake Store API.
Descarga productos y los devuelve como objetos Product.
Incluye cache local en JSON para evitar llamadas repetidas.
"""


from __future__ import annotations
import json
from pathlib import Path
from typing import List
import requests
from rich.console import Console
from models import Product

API_URL = "https://fakestoreapi.com/products"
CACHE_PATH = Path("data/products_cache.json")


def fetch_products(console: Console, use_cache: bool = True) -> List[Product]:
    if use_cache and CACHE_PATH.exist():
        console.print("[cyan]Leyendo productos desde cache...[/cyan]")
        data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    else:
        console.print("[yellow]Descargando productos de API...[/yellow]")
        resp = requests.get(API_URL, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CACHE_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
        console.print(f"[green]Cache guardado en {CACHE_PATH}[/green]")

    products: List[Product] = []
    for p in data:
        products.append(
            Product(
                id = p["id"],
                title = p["title"], 
                category = p["category"],
                price = float(p["price"]),
                description = p.get("description", "")
            )
        )
    return products
