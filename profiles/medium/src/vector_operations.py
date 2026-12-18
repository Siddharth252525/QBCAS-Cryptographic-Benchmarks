def inner_product(
    x: list[int],
    y: list[int],
    p: int
) -> int:
    """Compute the modular inner product."""

    if len(x) != len(y):
        raise ValueError("Vector dimensions must match")

    return sum(a * b for a, b in zip(x, y)) % p
