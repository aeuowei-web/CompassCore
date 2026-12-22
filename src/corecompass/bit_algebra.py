"""CoreCompass Bit-Algebra: Zero-Float CPU-Native Integer Primitives (Theorems T1-T12)."""

from __future__ import annotations

__all__ = ["delta_bit", "delta_bit_p2", "natural_u", "info_bits", "bit_density", "density_ge"]


def delta_bit(a: int, b: int) -> int:
    """Exact discrete log2-ratio in integer bits: bit_length(max(1, a)) - bit_length(max(1, b))."""
    return max(1, a).bit_length() - max(1, b).bit_length()


def delta_bit_p2(a: int, b: int) -> int:
    """Theorem T11: Strictly uint64-safe 0.25-bit shift-invariant bit-length difference (`p = 2`)."""
    a1 = max(1, a)
    b1 = max(1, b)
    sa = max(0, a1.bit_length() - 15)
    sb = max(0, b1.bit_length() - 15)
    ma = a1 >> sa
    mb = b1 >> sb
    ma2 = ma * ma
    mb2 = mb * mb
    return ((ma2 * ma2).bit_length() - (mb2 * mb2).bit_length()) + (sa - sb) * 4


def natural_u(n_total: int) -> int:
    """Theorem T2: Unique natural corpus upper bound `U = delta_bit^(2)(N, 1)`."""
    return max(4, delta_bit_p2(max(2, n_total), 1))


def info_bits(n_total: int, df: int) -> int:
    if df <= 0 or n_total <= 0:
        return 0
    return max(1, delta_bit(n_total, df) + 1)


def bit_density(raw_bits: int, shell_size: int) -> int:
    if raw_bits <= 0:
        return 0
    len_bits = max(2, max(1, shell_size).bit_length())
    return (raw_bits * 8) // len_bits


def density_ge(bits_a: int, size_a: int, bits_b: int, size_b: int) -> bool:
    """Theorem T3: Zero-magic-number exact cross-multiplication MDL density comparison."""
    la = max(2, max(1, size_a).bit_length())
    lb = max(2, max(1, size_b).bit_length())
    return bits_a * lb >= bits_b * la
