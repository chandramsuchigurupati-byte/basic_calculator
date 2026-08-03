def add(a: float, b: float) -> float:
    """Returns the sum of a and b."""
    return float(a) + float(b)

def subtract(a: float, b: float) -> float:
    """Returns the difference of a and b."""
    return float(a) - float(b)

def multiply(a: float, b: float) -> float:
    """Returns the product of a and b."""
    return float(a) * float(b)

def divide(a: float, b: float) -> float:
    """Returns the division of a by b. Raises ValueError on division by zero."""
    val_b = float(b)
    if val_b == 0:
        raise ValueError("Division by zero is not allowed.")
    return float(a) / val_b
