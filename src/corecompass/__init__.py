"""CoreCompass — Zero-float, zero-magic-number pure-integer multi-hop bridge & residual navigator."""

from __future__ import annotations

from corecompass.bit_algebra import bit_density, delta_bit, density_ge, info_bits
from corecompass.compass import CompassShell, CoreCompass, compass_atoms

__version__ = "1.0.0"
__all__ = [
    "CoreCompass",
    "CompassShell",
    "compass_atoms",
    "delta_bit",
    "info_bits",
    "bit_density",
    "density_ge",
    "__version__",
]
