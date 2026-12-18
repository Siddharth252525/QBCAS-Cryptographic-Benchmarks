import hashlib


def hash_digest(data: bytes, algorithm: str) -> bytes:
    """Compute the configured cryptographic hash digest."""
    return hashlib.new(algorithm, data).digest()
