import unittest
import statistics
from fractions import Fraction

from src.hash_operations import hash_digest

from src.random_generation import (
    random_element,
    uniform_vector
)

from src.matrix_operations import (
    matrix_shape,
    matrix_rank_mod_p,
    generate_matrix,
    matrix_vector_product,
    transposed_matrix_vector_product
)

from src.vector_operations import inner_product

from src.norm_verification import (
    centered_representative,
    squared_norm,
    norm_verification
)

from src.gaussian_sampler import (
    DiscreteGaussianSampler
)


class TestPrimitives(unittest.TestCase):

    # Synthetic correctness parameters only.
    p = 101

    def test_01_hash(self):

        expected = (
            "ddaf35a193617abacc417349ae204131"
            "12e6fa4e89a97ea20a9eeee64b55d39a"
            "2192992a274fc1a836ba3c23a3feebbd"
            "454d4423643ce80e2a9ac94fa54ca49f"
        )

        self.assertEqual(
            hash_digest(b"abc", "sha512").hex(),
            expected
        )

    def test_02_random_element(self):

        for _ in range(1000):
            x = random_element(self.p)
            self.assertTrue(0 <= x < self.p)

    def test_03_uniform_vector(self):

        x = uniform_vector(256, self.p)

        self.assertEqual(len(x), 256)

        self.assertTrue(
            all(0 <= a < self.p for a in x)
        )

    def test_04_matrix_rank(self):

        self.assertEqual(
            matrix_rank_mod_p(
                [[1, 2, 3], [4, 5, 6]], self.p
            ), 2
        )

        self.assertEqual(
            matrix_rank_mod_p(
                [[1, 2, 3], [2, 4, 6]], self.p
            ), 1
        )

        self.assertEqual(
            matrix_rank_mod_p(
                [[0, 0, 0], [0, 0, 0]], self.p
            ), 0
        )

        self.assertEqual(
            matrix_rank_mod_p(
                [[0, 1, 2], [1, 0, 3]], self.p
            ), 2
        )

        self.assertEqual(
            matrix_rank_mod_p(
                [[1, 0, 0], [0, 101, 0]], self.p
            ), 1
        )

    def test_05_matrix_generation(self):

        for _ in range(10):

            G = generate_matrix(8, 16, self.p)

            self.assertEqual(
                matrix_shape(G), (8, 16)
            )

            self.assertEqual(
                matrix_rank_mod_p(G, self.p), 8
            )

            self.assertTrue(
                all(
                    0 <= a < self.p
                    for row in G
                    for a in row
                )
            )

    def test_06_matrix_vector_product(self):

        G = [[1, 2, 3], [4, 5, 6]]

        self.assertEqual(
            matrix_vector_product(
                G, [7, 8, 9], self.p
            ),
            [50, 21]
        )

    def test_07_transposed_product(self):

        G = [[1, 2, 3], [4, 5, 6]]

        self.assertEqual(
            transposed_matrix_vector_product(
                G, [10, 20], self.p
            ),
            [90, 19, 49]
        )

    def test_08_inner_product(self):

        self.assertEqual(
            inner_product(
                [1, 2, 3], [4, 5, 6], self.p
            ), 32
        )

        self.assertEqual(
            inner_product(
                [100, 100], [100, 100], self.p
            ), 2
        )

    def test_09_norm_verification(self):

        self.assertEqual(
            centered_representative(100, self.p),
            -1
        )

        self.assertEqual(
            squared_norm([3, 97], self.p), 25
        )

        self.assertTrue(
            norm_verification(
                [3, 97], self.p, Fraction(5)
            )
        )

        self.assertFalse(
            norm_verification(
                [3, 97], self.p, Fraction(4)
            )
        )

        self.assertTrue(
            norm_verification(
                [1, 1], self.p, Fraction("1.5")
            )
        )

    def test_10_gaussian_sampler(self):

        sampler = DiscreteGaussianSampler(
            sigma="3.2",
            precision_bits=128,
            convention="standard"
        )

        self.assertEqual(
            sampler.cdt[-1], 2**128
        )

        self.assertTrue(
            all(
                a <= b for a, b in zip(
                    sampler.cdt,
                    sampler.cdt[1:]
                )
            )
        )

        samples = sampler.sample_vector(100000)

        self.assertTrue(
            all(
                isinstance(x, int)
                and abs(x) <= sampler.radius
                for x in samples
            )
        )

        mean = statistics.mean(samples)
        std = statistics.stdev(samples)

        self.assertLess(abs(mean), 0.1)
        self.assertLess(abs(std - 3.2), 0.1)

        print(
            f"\nGaussian sanity check: "
            f"mean={mean:.6f}, std={std:.6f}"
        )

    def test_11_lattice_gaussian(self):

        sampler = DiscreteGaussianSampler(
            sigma="3.2",
            precision_bits=128,
            convention="lattice"
        )

        self.assertEqual(
            sampler.cdt[-1], 2**128
        )

        self.assertEqual(
            len(sampler.sample_vector(256)), 256
        )

    def test_12_transpose_identity(self):

        G = generate_matrix(8, 16, self.p)

        x = uniform_vector(16, self.p)
        u = uniform_vector(8, self.p)

        Gx = matrix_vector_product(
            G, x, self.p
        )

        GTu = transposed_matrix_vector_product(
            G, u, self.p
        )

        self.assertEqual(
            inner_product(Gx, u, self.p),
            inner_product(x, GTu, self.p)
        )

    def test_13_large_integer_arithmetic(self):

        q = 2**160 - 47

        G = [[q - 1, q - 2, q - 3]]
        x = [q - 1, q - 1, q - 1]

        self.assertEqual(
            matrix_vector_product(G, x, q),
            [6]
        )

    def test_14_invalid_dimensions(self):

        with self.assertRaises(ValueError):

            matrix_vector_product(
                [[1, 2, 3], [4, 5, 6]],
                [1, 2],
                self.p
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
