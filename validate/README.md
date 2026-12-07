# validate

Both scripts use the Python standard library only and read the saved outputs in results/. Run them from the package folder.

- `validate_extension.py [--out results/extension-validation.json]`: a separate validator written from PROTOCOL.md that imports nothing from src/ or scripts/. It rebuilds every cell from integer counts in exact fractions, recomputes both primary rates with Clopper-Pearson intervals, checks the receipts, fold sizes, identities and the seal, and plants 12 corruptions that it must reject. Expected output: `{"passed": true, "checks": 31, "failed": [], "corruptions_rejected": 12, "corruptions": 12}`.
- `compare_rerun.py [--rerun-dir results/rerun] [--out results/rerun.json]`: compares the clean rerun with the first run by the protocol's rule (training errors, leaves, depth and cell class exact; timings excluded). Expected output starts with `{"matched": true, "differences": 0`.

To check without touching the saved records, point `--out` at a temporary folder, for example `--out "$(mktemp -d)/rerun.json"`.
