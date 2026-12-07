# Third-party notices

## Design guidance

- Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), Creative Commons Attribution 4.0 International (CC BY 4.0), read at commit 620163e. Its SKILL.md and references/signs.md guided the site design and the review recorded in website/UNSLOP_REVIEW.md. No Unslop text, code or image is copied into the site.

## Software

- gosdt 1.0.4 from PyPI (https://pypi.org/project/gosdt/), built from https://github.com/ubc-systopia/gosdt-guesses, BSD 3-Clause. Installed into environment/.venv from the lockfile; the study code calls it and copies none of its files.
- Vite and TypeScript, development dependencies of website/ (MIT and Apache-2.0), installed by npm from website/package-lock.json. They build the site. The built script contains Vite's small module preload helper (MIT); nothing else from either package ships.

## Data

- COMPAS as bundled in gosdt-guesses at commit b9116d0 (datasets/compas.csv), from https://github.com/propublica/compas-analysis, which has no license file. The paper describes its datasets as publicly available without license. SOURCES.md has the details.
