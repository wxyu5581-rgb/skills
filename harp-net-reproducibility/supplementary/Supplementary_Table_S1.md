# Supplementary Table S1. Dataset, model, training and noise parameters

This table records values explicitly stated in the revised manuscript. "MISSING" marks historical information that must be recovered for exact replication.

| Category | Parameter | Value | Source | Status |
|---|---|---|---|---|
| Runtime | Python version | 3.11.9 | Section 3.1.1 | Reported |
| Runtime | PyTorch version | 2.7.1 | Section 3.1.1 | Reported |
| Runtime | CUDA version | 12.8 | Section 3.1.1 | Reported |
| Runtime | GPU | RTX 5070 Ti | Section 3.1.1 | Reported |
| UCONN | Sampling frequency (Hz) | 20000 | Sections 3.1.1 and 3.2.1 | Reported |
| UCONN | Original recording length (samples) | 3600 | Section 3.1.2 | Reported |
| UCONN | Original recordings | 936 | Section 3.1.2 | Reported |
| UCONN | Class count | 9 | Section 3.1.2 | Reported |
| UCONN | Recordings per class | 104 | Section 3.1.2 | Reported |
| UCONN | Input length (samples) | 1024 | Section 3.1.1 | Reported |
| Split | Unit | Original recording before windows/noise | Section 3.1.2 | Reported |
| Split | Train/validation/test ratio | Approximately 70/15/15 | Section 3.1.2 | Reported |
| Split | Exact historical recording IDs | NOT PROVIDED | Manuscript Data Availability | MISSING |
| Split | Historical split seed | NOT PROVIDED | Not specified | MISSING |
| Train | Runs | 5 | Section 3.1.1 | Reported |
| Train | Actual five run seeds | NOT PROVIDED | Not specified | MISSING |
| Train | Batch size | 32 | Section 3.1.1 | Reported |
| Train | Optimizer | AdamW | Section 3.1.1 | Reported |
| Train | Initial learning rate | 0.001 | Section 3.1.1 | Reported |
| Train | Weight decay | 0.0001 | Section 3.1.1 | Reported |
| Train | Learning-rate schedule | Cosine annealing | Section 3.1.1 | Reported |
| Train | Maximum epochs | 100 | Section 3.1.1 | Reported |
| Train | Minimum epochs | 30 | Section 3.1.1 | Reported |
| Train | Early stopping patience | 15 | Section 3.1.1 | Reported |
| Train | Gradient clipping | 1.0 | Section 3.1.1 | Reported |
| Train | Checkpoint selection | Validation based | Section 4.1.4 | Reported |
| Train | Per-SNR training | Distinct AWGN-trained checkpoint at each SNR | Section 3.1.2 | Reported |
| Train | Fine-tune on pink noise | No | Section 3.1.2 | Reported |
| Model | Time-domain embedding | 256 | Section 3.1.1 | Reported |
| Model | Frequency-domain embedding | 128 | Section 3.1.1 | Reported |
| Model | TCN dropout | 0.2 | Section 3.1.1 | Reported |
| Model | Classifier dropout | 0.5 | Section 3.1.1 | Reported |
| PG-CFBS | Coarse band count | 10 | Section 3.1.1 | Reported |
| PG-CFBS | Coarse Top-K | 2 | Sections 2.3.2 and 3.1.1 | Reported |
| PG-CFBS | Refined subbands per retained coarse band | 5 | Section 2.3.3 | Reported |
| PG-CFBS | Final Top-K | 2 | Section 2.3.3 | Reported |
| PG-CFBS | Selection temperature | 0.2 | Sections 2.3.2 and 3.1.1 | Reported |
| PG-CFBS | Coarse mask transition temperature | 0.01 | Section 2.3.1 | Reported |
| PG-CFBS | Normalized bandwidth range | 0.03 to 0.95 | Section 2.3.1 | Reported |
| PG-CFBS | Initial normalized bandwidth | 0.08 | Section 2.3.1 | Reported |
| PG-CFBS | Initial left-boundary range | 0.02 to 0.34 | Section 2.3.1 | Reported |
| PG-CFBS | Data score weight | 1.0 | Section 2.3.2 | Reported |
| PG-CFBS | Confidence weight | 0.35 | Section 2.3.2 | Reported |
| PG-CFBS | Physics score weight | 3.0 | Section 2.3.2 | Reported |
| Frequency prior | Harmonic orders | 1,2,3,4 | Section 2.3.2 | Reported |
| Frequency prior | Sideband orders | -2,-1,0,1,2 | Section 2.3.2 | Reported |
| Frequency prior | UCONN selected gear tooth count | 32 | Table 2 | Reported |
| Frequency prior | UCONN input shaft frequency (Hz) | 22.222 | Table 2 | Reported |
| Frequency prior | UCONN GMF (Hz) | 711.111 | Table 2 | Reported |
| Frequency prior | UCONN frequency bin (Hz) | 19.53125 | Table 2 Note | Reported |
| Frequency prior | Target Gaussian sigma (FFT bins) | 10 | Table 2 Note | Reported |
| Frequency prior | Background outer Gaussian sigma (FFT bins) | 30 | Table 2 Note | Reported |
| GES2N | Epochs 1-10 lambda | 0.12 | Section 2.4 | Reported |
| GES2N | Epochs 11-40 lambda | 0.2 | Section 2.4 | Reported |
| GES2N | Epochs 41-80 lambda | 0.3 | Section 2.4 | Reported |
| GES2N | Epochs 81-100 lambda | 0.35 | Section 2.4 | Reported |
| Noise | Training noise | AWGN | Section 3.1.2 | Reported |
| Noise | SNRs (dB) | -8,-6,-4,-2,0 | Section 3.1.2 | Reported |
| Noise | Test noise types | AWGN; Laplace; pink; impulsive | Section 3.1.2 | Reported |
| Noise | Pink PSD exponent | 1.0 | Section 3.1.2 | Reported |
| Noise | Impulsive noise type | Bernoulli-Gaussian single-sample | Section 3.1.2 | Reported |
| Noise | Impulse probability | 0.01 | Section 3.1.2 | Reported |
| Noise | Noise normalization | Mean-centered; segment-power matched to target SNR | Section 3.1.2 | Reported |
| Noise | Post-injection input normalization | Z-score | Section 3.1.2 | Reported |
| Noise | Historical noise generator implementation | NOT PROVIDED | Not specified | MISSING |
| Noise | Actual test-noise random seeds | NOT PROVIDED | Not specified | MISSING |
| UCONN | Window stride/tail policy | NOT SPECIFIED | Section 3.1.2 | MISSING |