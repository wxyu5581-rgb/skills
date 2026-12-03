#!/usr/bin/env python3
"""Publication-support reference noise generator for the HARP-Net UCONN protocol.

This is a new, runnable implementation of the noise descriptions in the manuscript,
NOT an authenticated copy of the historical noise-generation code. Exact run-level
replication requires checking RNG algorithms, seed lists, normalization and original
recording manifests against the training scripts used for the reported results.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
from pathlib import Path
import numpy as np

NOISE_TYPES = ("awgn", "laplace", "pink", "impulsive")
SNR_LEVELS_DB = (-8, -6, -4, -2, 0)
EPS = 1e-20


def reproducible_rng(base_seed: int, sample_id: str, noise_type: str, snr_db: float) -> np.random.Generator:
    """Stable per-sample seed independent of input order, across Python processes."""
    label = f"HARP-UCONN|{base_seed}|{sample_id}|{noise_type}|{snr_db:g}"
    digest = hashlib.sha256(label.encode("utf-8")).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def make_raw_noise(n: int, noise_type: str, rng: np.random.Generator,
                   pink_exponent: float = 1.0, impulse_probability: float = 0.01) -> np.ndarray:
    """Generate a zero-mean noise realization; scaling to the target SNR occurs later."""
    if n < 2:
        raise ValueError("Signal length must be at least 2")
    if noise_type == "awgn":
        noise = rng.normal(0.0, 1.0, n)
    elif noise_type == "laplace":
        noise = rng.laplace(0.0, 1.0, n)
    elif noise_type == "pink":
        # PSD proportional to f^-pink_exponent; hence Fourier AMPLITUDE f^(-alpha/2).
        # DC is explicitly excluded so no divide-by-zero or low-frequency singularity.
        freq = np.fft.rfftfreq(n, d=1.0)
        coeff = rng.normal(size=freq.size) + 1j * rng.normal(size=freq.size)
        weights = np.zeros_like(freq)
        nonzero = freq > 0
        weights[nonzero] = freq[nonzero] ** (-pink_exponent / 2.0)
        coeff *= weights
        coeff[0] = 0.0
        if n % 2 == 0:
            coeff[-1] = coeff[-1].real + 0j
        noise = np.fft.irfft(coeff, n=n)
    elif noise_type == "impulsive":
        if not 0 < impulse_probability <= 1:
            raise ValueError("Impulse probability must be in (0, 1]")
        # Bernoulli-Gaussian, single-sample impulses: independent gate at each sample.
        # A rare zero-event window is redrawn so positive target noise power is possible.
        for _ in range(100):
            gate = rng.random(n) < impulse_probability
            if gate.any():
                break
        else:
            raise RuntimeError("Unable to create non-empty impulse realization")
        noise = gate * rng.standard_normal(n)
    else:
        raise ValueError(f"Unknown noise type {noise_type!r}; expected one of {NOISE_TYPES}")
    return np.asarray(noise, dtype=np.float64) - float(np.mean(noise))


def corrupt_segment(clean: np.ndarray, noise_type: str, snr_db: float,
                    rng: np.random.Generator, *, normalize: bool = True,
                    pink_exponent: float = 1.0, impulse_probability: float = 0.01):
    """Mean-center noise, power-match at the segment level, then optionally Z-score.

    SNR is measured BEFORE Z-score normalization: 10log10(P_signal/P_noise).
    The clean signal is not mean-centered before SNR estimation; use the original
    manuscript's exact definition if it differs.
    Returns (noisy_signal, realized_snr_db).
    """
    signal = np.asarray(clean, dtype=np.float64)
    if signal.ndim != 1 or signal.size < 2:
        raise ValueError("Each input must be a one-dimensional window with >= 2 samples")
    if not np.all(np.isfinite(signal)):
        raise ValueError("Non-finite signal values")
    p_signal = np.mean(signal ** 2)
    if p_signal <= EPS:
        raise ValueError("A zero-power window cannot be SNR-scaled")
    noise = make_raw_noise(signal.size, noise_type, rng, pink_exponent, impulse_probability)
    p_noise = float(np.mean(noise ** 2))
    if p_noise <= EPS:
        raise ValueError("Noise realization has zero power")
    desired_p_noise = p_signal / (10.0 ** (snr_db / 10.0))
    scaled_noise = noise * np.sqrt(desired_p_noise / p_noise)
    actual_snr = 10.0 * np.log10(p_signal / np.mean(scaled_noise ** 2))
    y = signal + scaled_noise
    if normalize:
        y = (y - y.mean()) / max(float(y.std()), 1e-12)
    return np.asarray(y, dtype=np.float32), float(actual_snr)


def main():
    ap = argparse.ArgumentParser(description="Generate fixed, auditable cross-noise UCONN windows")
    ap.add_argument("--input-npy", required=True, type=Path, help="Clean 1024-point windows: [num_windows, 1024]")
    ap.add_argument("--ids-csv", required=True, type=Path, help="CSV with unique window_id column")
    ap.add_argument("--output-dir", required=True, type=Path)
    ap.add_argument("--noise", choices=NOISE_TYPES, required=True)
    ap.add_argument("--snr-db", type=float, required=True)
    ap.add_argument("--seed", type=int, required=True, help="One explicit evaluation seed; not a claim about the historical paper's seeds")
    ap.add_argument("--pink-exponent", type=float, default=1.0)
    ap.add_argument("--impulse-probability", type=float, default=0.01)
    ap.add_argument("--no-zscore", action="store_true")
    args = ap.parse_args()
    x = np.load(args.input_npy, allow_pickle=False)
    if x.ndim != 2 or x.shape[1] != 1024:
        raise ValueError(f"Expected [n, 1024] clean windows, got {x.shape}")
    with args.ids_csv.open(newline="", encoding="utf-8") as f:
        ids = [r["window_id"].strip() for r in csv.DictReader(f)]
    if len(ids) != len(x) or len(set(ids)) != len(ids) or any(not i for i in ids):
        raise ValueError("Provide exactly one unique, nonblank window_id per input window")
    y = np.empty_like(x, dtype=np.float32)
    log_rows = []
    for idx, (row, wid) in enumerate(zip(x, ids)):
        rng = reproducible_rng(args.seed, wid, args.noise, args.snr_db)
        y[idx], realized = corrupt_segment(row, args.noise, args.snr_db, rng,
             normalize=not args.no_zscore, pink_exponent=args.pink_exponent,
             impulse_probability=args.impulse_probability)
        log_rows.append({"window_id":wid, "noise":args.noise, "snr_db":args.snr_db,
                        "seed":args.seed, "realized_snr_db":f"{realized:.8f}"})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    outfile = args.output_dir / f"{args.noise}_snr{args.snr_db:g}_seed{args.seed}.npy"
    np.save(outfile, y)
    with (args.output_dir / f"{outfile.stem}_metadata.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log_rows[0])); w.writeheader(); w.writerows(log_rows)
    print(f"Wrote {outfile} ({len(y)} windows); mean realized SNR = {np.mean([float(r['realized_snr_db']) for r in log_rows]):.6f} dB")

if __name__ == "__main__":
    main()