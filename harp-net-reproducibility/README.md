# HARP-Net reproducibility support materials (UCONN)

**Status: draft reference package, NOT a verified full replication archive.**
This public-support package covers the minimum reviewer request for a documented noise generator,
configuration tables, and validation/export tooling for original-recording split identifiers. It does
**not** distribute HARP-Net model weights or the original training implementation, and it cannot
establish the historical split lists until the training-run records are supplied.

## Files

- `scripts/noise_generation.py`: working NumPy implementations of AWGN, Laplace, pink (1/f PSD),
  and Bernoulli–Gaussian impulsive noise. Every noise realization is centered and scaled to the
  requested segment-level SNR, followed by optional sample-wise Z-score normalization. Uses a
  stable SHA-256 per-window seed derivation to make reference outputs reproducible across runs.
- `scripts/export_recording_splits.py`: validates and exports actual original-recording IDs
  from the authors' historical `recording_id,label,split` index; **it does not invent a split**.
- `scripts/check_release.py`: blocks an incomplete release without real recording lists.
- `config/experiment_config.json`: manuscript-derived UCONN experimental configuration.
- `supplementary/Supplementary_Table_S1.md` and `.csv`: hyperparameter and provenance table.
- `tests/test_scripts.py`: behavior and numerical tests, **not a benchmark reproduction**.

## Environment and quick test

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/check_release.py   # EXPECTED TO FAIL until historical splits are supplied
```

## Generate a fixed evaluation set

Prepare `clean_windows.npy` with shape `(n_windows, 1024)` from the correct original-recording
test subset. Prepare `window_ids.csv` with header `window_id` and a unique stable ID for each
window, e.g. `<recording_id>__offset_0000`.

```bash
python scripts/noise_generation.py \
  --input-npy clean_windows.npy \
  --ids-csv window_ids.csv \
  --output-dir out --noise pink --snr-db -8 --seed 12345
```

Use the same test corruption files for each compared model to prevent differences introduced
by test noise realizations. For *each SNR*, evaluate the corresponding **AWGN-trained checkpoint**
on the non-Gaussian test signals, with no extra optimization/fine-tuning.

## Interpretation and provenance

- Manuscript: UCONN 936 original recordings, 9 conditions x 104, 3600 samples per recording,
  original-recording-level approximate 70/15/15 train/validation/test, 1024-point windows.
- Training: distinct SNR-specific AWGN-augmented models at -8, -6, -4, -2 and 0 dB;
  five random-seed runs; AdamW 0.001 / 1e-4, 100 maximum epochs, 30 minimum,
  early stopping patience 15, batch 32, cosine scheduler, gradient clipping at 1.0.
- Noise: 1/f pink PSD exponent 1, Bernoulli–Gaussian isolated impulses with probability 0.01,
  zero-mean Laplace noise, zero-mean AWGN; segment-wise noise-power scaling; then Z-score.
- The published manuscript **does not specify** the historical NumPy/Torch RNG and their seeds,
  source preprocessing code, stride/tail handling for UCONN, or actual original-recording IDs.
  Accordingly, this newly written generator is consistent with the manuscript-level noise model,
  but **must not be asserted to be the exact historical generator** without comparison against
  the original implementation and benchmark data.
- `--seed` values in README examples are illustrative, not the original 5 model seeds.

## Before journal submission / claiming public reproducibility

1. Replace the split placeholder with original recording-level lists and run `check_release.py`.
2. Confirm `noise_generation.py` matches the originally executed generator (especially noise
   RNG, sequence generation, normalization, 1/f finite-bin rule, and UCONN segmentation).
3. Record actual run seeds, test-noise seeds, selected checkpoints and source data version/hash.
4. If historical scripts differ, publish the **real executed script** instead and explain the
   distinction in the manuscript and response letter.
5. Do not attribute this package to MCC5-THU splits or full neural-network retraining.

## License and citation

This supplementary reference code is offered under the MIT License. Dataset ownership and
licensing remain with the original UCONN and MCC5-THU providers. Cite the associated HARP-Net
manuscript when applicable; do not cite this draft as a verified experimental record.