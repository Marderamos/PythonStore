from __future__ import annotations
from datetime import datetime
import random

def generate_invoice_number() -> str:
    return datetime.now().strftime("%Y%m%d%H%M%S") + f"-{random.randint(100, 999)}" # "14/08/2025 21:46:34-101"
