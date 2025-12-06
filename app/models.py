from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass  # Decorador
class Product:
    id: int
    title: str
    category: str
    price: float
    description: str


@dataclass
class CartItem:
    product: Product
    quantity: int = 1

    @property  # Convierta la funciones en propiedas
    def total(self) -> float:
        return self.product.price * self.quantity


@dataclass
class Cart:
    items: List[CartItem] = field(default_factory=list)

    def add(self, product: Product, quantity: int = 1):
        for item in self.items:
            # Buscar si ya existe el producto en el carrito
            if item.product.id == product.id:
                item.quantity += quantity
                return  # Si ya existe, solo actualizar la cantidad
        # Si no existe, agregar nuevo item
        self.items.append(CartItem(product, quantity))
        
    def remove(self, product_id: int, quantity: int | None = None):
        # ci = cart item
        for ci in list(self.items):  # list() para poder modificar mientras iteramos
            if ci.product.id == product_id:
                if quantity is None or quantity >= ci.quantity:
                    self.items.remove(ci)  # Elimina toda la línea
                else:
                    ci.quantity -= quantity  # Resta parcialmente
                return True
        return False  # No se encontró

    def is_empty(self) -> bool:
        return len(self.items) == 0
    
    def clear(self):
        self.items.clear() # .clear() elimina todos los items del carrito
        
    @property
    def subtotal(self) -> float:
        return sum(i.total for i in self.items)
    
    def to_rows(self):
        for ci in self.items:
            # Yield devuelve un generador de filas
            # cada fila es una lista de valores
            yield [
                str(ci.product.id),
                ci.product.title[:40],
                str(ci.quantity),
                f"{ci.product.price:.2f}",
                f"{ci.total:.2f}",
            ]


@dataclass
class Invoice:
    number: str
    created_at: datetime
    items: List[CartItem]
    tax_rate: float = 0.16  # 16% IVA
    discount_rate: float = 0.0

    @property
    def subTotal(self) -> float:
        return sum(item.total for item in self.items)

    @property
    def discount(self) -> float:
        # Monto descontado sobre el subtotal
        return self.subTotal * self.discount_rate

    @property
    def taxable_base(self) -> float:
        # Base sobre la cual se calcula el impuesto (después del descuento)
        return self.subTotal - self.discount

    @property
    def tax(self) -> float:
        # Monto del impuesto sobre la base gravable
        return self.taxable_base * self.tax_rate

    @property
    def total(self) -> float:
        return self.taxable_base + self.tax

    def to_dict(self):
        return {
            "Number": self.number,
            "Created_at": self.created_at.isoformat(),
            "Subtotal": self.subTotal,
            "Discount_rate": self.discount_rate,
            "Discount": self.discount,
            "Tax": self.tax,
            "Total": self.total,
            "Items": [
                {
                    "id": it.product.id,
                    "title": it.product.title,
                    "quantity": it.quantity,
                    "unit_price": it.product.price,
                    "line_total": it.total
                }
                for it in self.items
            ]
        }
