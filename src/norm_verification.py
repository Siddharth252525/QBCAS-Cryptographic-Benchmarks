from fractions import Fraction


def centered_representative(a: int, p: int) -> int:
    """Return the centered integer representative."""

    a = a % p

    if a > p // 2:
        a -= p

    return a


def squared_norm(x: list[int], p: int) -> int:
    """Compute the exact squared Euclidean norm."""

    return sum(
        centered_representative(a, p) ** 2
        for a in x
    )


def norm_verification(
    x: list[int],
    p: int,
    beta_sig: Fraction
) -> bool:
    """Verify the norm using an exact comparison."""

    if beta_sig < 0:
        raise ValueError("Norm bound must be nonnegative")

    return squared_norm(x, p) <= beta_sig ** 2
