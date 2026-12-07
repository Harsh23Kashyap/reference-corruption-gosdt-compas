# Website

Static site for this study: the paper and the dose-0 reproduction, the corrupted-reference extension with its crossing chart, and the run ledger application.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `SITE_BASE` sets the base path (default `./`).
- `build/project_data.py` writes `public/data.json` from the validated results only; it stops if a validation did not pass, a validated input changed or the clean rerun did not match.
- `npm run check` runs `build/check_projection.py`: every projected field against a fresh projection, every cell's class re-derived from integer counts, every claim sentence on the page against claims.json.
- `python3 website/tools/check_export.py <file>` (from the package folder) checks a case exported from the run ledger.
- `npm run preview` serves `dist/` on 127.0.0.1.
- UI-SPEC.md is the design contract; palette.json lists every declared color pair; qa.config.json drives the QA runner.
