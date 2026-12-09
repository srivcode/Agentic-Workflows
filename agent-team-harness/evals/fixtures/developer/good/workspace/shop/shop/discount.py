from datetime import date

CODES = {"SAVE10": (0.10, date(2099, 1, 1)), "OLD5": (0.05, date(2000, 1, 1))}


def apply(total: float, code: str, today: date) -> float:
    rate, expires = CODES[code.strip().upper()]
    if expires < today:
        raise ValueError("expired")
    return round(total * (1 - rate), 2)
