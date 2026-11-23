"""rPPG signal extraction methods (Step 4: Green baseline; Step 5: CHROM & POS)."""

import numpy as np


def extract_green_signal(rgb_buffer: np.ndarray) -> np.ndarray:
    """Extract raw Green channel signal from an (N, 3) RGB buffer."""
    rgb = np.asarray(rgb_buffer, dtype=np.float64)
    if rgb.ndim != 2 or rgb.shape[1] != 3:
        raise ValueError(f"Expected (N, 3) RGB array, got shape {rgb.shape}")
    return rgb[:, 1]


def extract_rppg_signal(rgb_buffer: np.ndarray, method: str = "green") -> np.ndarray:
    """Dispatch rPPG extraction by method name."""
    name = method.lower()
    if name == "green":
        return extract_green_signal(rgb_buffer)
    raise NotImplementedError(
        f"Method '{method}' is planned for Step 5 (currently implemented: 'green')."
    )

