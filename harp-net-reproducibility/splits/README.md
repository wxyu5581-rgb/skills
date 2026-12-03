# Historical recording split manifests: NOT YET PRESENT

**Do not create these files with a new random split and call them the paper's splits.**
The current manuscript gives only 936 original UCONN recordings (9 classes x 104), with an
approximately 70/15/15 original-recording-level stratified split. The actual identifiers
and historical random seed are not in the manuscript or supplied files.

Obtain the ORIGINAL training run's mapping of each recording to split and class. Then save
`recording_id,label,split` rows to `original_recording_index.csv` (one row per original
3600-point recording; split one of `train`, `validation`, `test`). Run:

```bash
python scripts/export_recording_splits.py --original-index original_recording_index.csv \
    --output-dir splits --expect-uconn
python scripts/check_release.py
```

This writes the three original recording lists, a sorted master CSV, and SHA-256 checksum.
The exporter refuses duplicate recording IDs or implausible dataset counts.

If only pre-windowed `X_train.npy` / `X_test.npy` arrays survive, the historical original
recording identifiers cannot generally be reconstructed reliably from their shapes.
Recover filenames/IDs from the original data-loader or training experiment logs.

For MCC5-THU, separate held-out recording ID manifests would be required to substantiate
its cross-condition results. They are **not** asserted or represented by this UCONN-only kit.