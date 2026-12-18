from .random_generation import uniform_vector


def matrix_shape(G: list[list[int]]) -> tuple[int, int]:
    """Validate rectangular matrix dimensions."""

    if not G or not G[0]:
        raise ValueError("Matrix must not be empty")

    n = len(G)
    m = len(G[0])

    if any(len(row) != m for row in G):
        raise ValueError("Matrix must be rectangular")

    return n, m


def matrix_rank_mod_p(G: list[list[int]], p: int) -> int:
    """Exact Gaussian elimination over a prime field."""

    n, m = matrix_shape(G)

    A = [[a % p for a in row] for row in G]

    rank = 0

    for col in range(m):

        pivot = next(
            (r for r in range(rank, n)
             if A[r][col] != 0),
            None
        )

        if pivot is None:
            continue

        A[rank], A[pivot] = A[pivot], A[rank]

        inverse = pow(A[rank][col], -1, p)

        for j in range(col, m):
            A[rank][j] = A[rank][j] * inverse % p

        for r in range(rank + 1, n):

            factor = A[r][col]

            if factor == 0:
                continue

            A[r][col] = 0

            for j in range(col + 1, m):
                A[r][j] = (
                    A[r][j] - factor * A[rank][j]
                ) % p

        rank += 1

        if rank == n:
            break

    return rank


def generate_matrix(
    n: int,
    m: int,
    p: int
) -> list[list[int]]:
    """Generate a uniform full-row-rank matrix."""

    if n <= 0 or m <= n:
        raise ValueError("Required dimensions: m > n > 0")

    while True:

        G = [uniform_vector(m, p) for _ in range(n)]

        if matrix_rank_mod_p(G, p) == n:
            return G


def matrix_vector_product(
    G: list[list[int]],
    x: list[int],
    p: int
) -> list[int]:
    """Compute Gx mod p, producing n elements."""

    n, m = matrix_shape(G)

    if len(x) != m:
        raise ValueError("Vector must have m elements")

    return [
        sum(a * b for a, b in zip(row, x)) % p
        for row in G
    ]


def transposed_matrix_vector_product(
    G: list[list[int]],
    u: list[int],
    p: int
) -> list[int]:
    """Compute G^T u mod p, producing m elements."""

    n, m = matrix_shape(G)

    if len(u) != n:
        raise ValueError("Vector must have n elements")

    return [
        sum(G[i][j] * u[i] for i in range(n)) % p
        for j in range(m)
    ]
