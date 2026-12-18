import secrets


def random_element(p: int) -> int:
    """Uniform random element in Z_p."""
    return secrets.randbelow(p)


def uniform_vector(m: int, p: int) -> list[int]:
    """Uniform m-dimensional vector over Z_p."""
    return [random_element(p) for _ in range(m)]
