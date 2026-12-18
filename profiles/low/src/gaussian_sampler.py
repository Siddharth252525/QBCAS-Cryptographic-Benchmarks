import secrets
from bisect import bisect_right
from decimal import Decimal, localcontext, ROUND_CEILING
from fractions import Fraction


class DiscreteGaussianSampler:
    """
    Finite-precision, truncated discrete Gaussian CDT sampler.

    The table is constructed once.
    Sampling uses cryptographically secure random bits.

    This is a benchmarking implementation, not a
    constant-time production cryptographic sampler.
    """

    def __init__(
        self,
        sigma,
        precision_bits: int,
        convention: str
    ):

        sigma = Decimal(str(sigma))

        if not sigma.is_finite() or sigma <= 0:
            raise ValueError("Sigma must be finite and positive")

        if precision_bits < 64:
            raise ValueError("Use at least 64 precision bits")

        if convention not in ("standard", "lattice"):
            raise ValueError("Unknown Gaussian convention")

        self.sigma = sigma
        self.precision_bits = precision_bits
        self.convention = convention
        self.scale = 1 << precision_bits

        with localcontext() as ctx:

            ctx.prec = precision_bits + 50

            # Conservative finite support.
            multiplier = (
                Decimal(2)
                * Decimal(precision_bits + 32)
                * Decimal(2).ln()
            ).sqrt()

            self.radius = max(
                1,
                int(
                    (sigma * multiplier).to_integral_value(
                        rounding=ROUND_CEILING
                    )
                )
            )

            if convention == "standard":
                coefficient = (
                    Decimal(1) / (2 * sigma ** 2)
                )
            else:
                from mpmath import mp

                with mp.workdps(ctx.prec + 10):
                    pi = Decimal(str(mp.pi))

                coefficient = pi / sigma ** 2

            self.values = list(
                range(-self.radius, self.radius + 1)
            )

            weights = [
                (-coefficient * Decimal(k * k)).exp()
                for k in self.values
            ]

        # Exact rational normalization of computed weights.
        weights = [Fraction(w) for w in weights]
        total = sum(weights)

        cumulative = Fraction(0)
        self.cdt = []

        for weight in weights:

            cumulative += weight

            threshold = int(
                cumulative * self.scale / total
            )

            self.cdt.append(threshold)

        self.cdt[-1] = self.scale

    def sample(self) -> int:
        """Sample one signed integer."""

        r = secrets.randbits(self.precision_bits)

        index = bisect_right(self.cdt, r)

        return self.values[index]

    def sample_vector(self, m: int) -> list[int]:
        """Sample m independent discrete Gaussian integers."""

        if m <= 0:
            raise ValueError("Dimension must be positive")

        return [self.sample() for _ in range(m)]

    def metadata(self) -> dict:
        return {
            "sampler": "Discrete Gaussian CDT",
            "sigma": str(self.sigma),
            "convention": self.convention,
            "precision_bits": self.precision_bits,
            "support_radius": self.radius,
            "table_entries": len(self.cdt),
            "constant_time": False,
            "finite_precision": True
        }
